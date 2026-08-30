"""Natural language query router — classify intent, route to analytics, respond."""
import json
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.models.user import User
from app.models.audit_log import AuditLog
from app.models.kpi_snapshots import KPISnapshot
from app.models.incidents import Incident

from llm.claude_client import call_claude
from llm.prompt_templates import SYSTEM_PROMPT, get_nlq_intent_prompt


async def route_question(question: str, user: User, db: AsyncSession) -> dict:
    """Parse intent → route to analytics → generate response."""
    # Step 1: Intent classification
    intent_prompt = get_nlq_intent_prompt(question, user.role, user.region)
    intent_response = call_claude(SYSTEM_PROMPT, intent_prompt, purpose="intent_classification", max_tokens=2000)

    # Log intent call
    db.add(AuditLog(
        id=uuid.uuid4(),
        user_id=user.id,
        event_type="llm_call",
        llm_model=intent_response.model,
        llm_input_tokens=intent_response.input_tokens,
        llm_output_tokens=intent_response.output_tokens,
        llm_cached_tokens=intent_response.cache_read_tokens,
        llm_cost_usd=intent_response.cost_usd,
        llm_purpose="intent_classification",
        latency_ms=intent_response.latency_ms,
        created_at=datetime.utcnow(),
    ))

    # Check if LLM returned an error (rate limit, API error, etc.)
    if intent_response.input_tokens == 0 and intent_response.output_tokens == 0:
        # LLM call failed — return the error directly
        await db.commit()
        return {
            "answer": intent_response.content,
            "intent": "error",
            "routing": "none",
            "routing_explanation": "LLM unavailable — cannot process question",
            "llm_meta": {
                "intent_model": intent_response.model,
                "intent_tokens": 0,
                "response_model": intent_response.model,
                "response_tokens": 0,
                "total_cost_usd": 0.0,
            },
        }

    try:
        intent = json.loads(intent_response.content)
    except json.JSONDecodeError:
        intent = {"intent": "general", "kpi_id": None}

    # Step 2: Route to analytics
    analytics_data = await _route_to_analytics(intent, user, db)

    # Step 3: Generate response
    response_prompt = f"""Answer this business question using the analytics data provided.

Question: "{question}"
User role: {user.role}
Region: {user.region or 'all'}

Analytics Result:
{json.dumps(analytics_data, indent=2, default=str)}

Provide a clear, concise answer. If the data doesn't fully answer the question, say so.
Keep your response under 200 words.

IMPORTANT: Return ONLY valid JSON matching this schema, with NO markdown backticks or code fences:
{{"headline": "short headline", "explanation_paragraphs": ["paragraph 1", "paragraph 2"], "key_drivers": ["driver 1", "driver 2"], "confidence_note": "caveat", "data_as_of": "date or N/A", "generated_by": "gemini-2.5-flash", "evidence_ids": []}}"""

    answer_response = call_claude(SYSTEM_PROMPT, response_prompt, purpose="nlq_response", max_tokens=8000)

    db.add(AuditLog(
        id=uuid.uuid4(),
        user_id=user.id,
        event_type="llm_call",
        llm_model=answer_response.model,
        llm_input_tokens=answer_response.input_tokens,
        llm_output_tokens=answer_response.output_tokens,
        llm_cached_tokens=answer_response.cache_read_tokens,
        llm_cost_usd=answer_response.cost_usd,
        llm_purpose="nlq_response",
        latency_ms=answer_response.latency_ms,
        created_at=datetime.utcnow(),
    ))
    await db.commit()

    return {
        "answer": answer_response.content,
        "intent": intent,
        "analytics_data": analytics_data,
        "routing_explanation": f"Intent: {intent.get('intent')} → Analytics: {analytics_data.get('method', 'direct')} → LLM: response generation",
        "llm_meta": {
            "intent_model": intent_response.model,
            "intent_tokens": intent_response.input_tokens + intent_response.output_tokens,
            "response_model": answer_response.model,
            "response_tokens": answer_response.input_tokens + answer_response.output_tokens,
            "total_cost_usd": intent_response.cost_usd + answer_response.cost_usd,
        },
    }


async def _route_to_analytics(intent: dict, user: User, db: AsyncSession) -> dict:
    """Route intent to appropriate data query."""
    intent_type = intent.get("intent", "general")
    kpi_id = intent.get("kpi_id")

    if intent_type == "kpi_lookup" and kpi_id:
        result = await db.execute(
            select(KPISnapshot)
            .where(KPISnapshot.kpi_id == kpi_id)
            .order_by(desc(KPISnapshot.snapshot_time))
            .limit(1)
        )
        snap = result.scalar_one_or_none()
        if snap:
            return {
                "method": "kpi_lookup",
                "kpi_id": kpi_id,
                "value": float(snap.value),
                "pct_change": float(snap.pct_change) if snap.pct_change else None,
                "confidence": float(snap.confidence_score) if snap.confidence_score else None,
                "time": snap.snapshot_time.isoformat(),
            }

    elif intent_type == "driver_query":
        result = await db.execute(
            select(Incident)
            .where(Incident.status.in_(["open", "investigating"]))
            .order_by(desc(Incident.detected_at))
            .limit(1)
        )
        incident = result.scalar_one_or_none()
        if incident:
            from app.models.drivers import Driver
            drv = await db.execute(
                select(Driver).where(Driver.incident_id == incident.id)
                .order_by(Driver.contribution_pct.desc()).limit(5)
            )
            drivers = drv.scalars().all()
            return {
                "method": "driver_analysis",
                "incident_kpi": incident.kpi_id,
                "pct_change": float(incident.pct_change),
                "drivers": [
                    {"dimension": d.driver_dimension, "value": d.driver_value,
                     "contribution": float(d.contribution_pct), "method": d.analysis_method}
                    for d in drivers
                ],
            }

    elif intent_type == "trend" and kpi_id:
        result = await db.execute(
            select(KPISnapshot)
            .where(KPISnapshot.kpi_id == kpi_id)
            .order_by(desc(KPISnapshot.snapshot_time))
            .limit(30)
        )
        snaps = result.scalars().all()
        return {
            "method": "trend",
            "kpi_id": kpi_id,
            "data_points": [
                {"time": s.snapshot_time.isoformat(), "value": float(s.value)}
                for s in reversed(snaps)
            ],
        }

    return {"method": "general", "message": "No specific analytics route matched"}
