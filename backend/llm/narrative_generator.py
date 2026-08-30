"""Generate persona-specific narratives using Claude, gated by confidence."""
import json
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.incidents import Incident
from app.models.drivers import Driver
from app.models.evidence import Evidence
from app.models.kpi_snapshots import KPISnapshot
from app.models.action_recommendations import ActionRecommendation
from app.models.audit_log import AuditLog

from llm.llm_guard import check_gate
from llm.claude_client import call_claude
from llm.prompt_templates import (
    SYSTEM_PROMPT, get_executive_prompt, get_analyst_prompt, get_manager_prompt,
)
from llm.structured_output import NarrativeResponse, AbstentionResponse


async def generate_narrative(incident_id, user_role: str, db: AsyncSession,
                             region: str = None) -> dict:
    """Main entry point for LLM narrative generation."""
    # Load incident
    inc_result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = inc_result.scalar_one_or_none()
    if not incident:
        return {"error": "Incident not found"}

    # Load confidence from latest snapshot
    snap_result = await db.execute(
        select(KPISnapshot)
        .where(KPISnapshot.kpi_id == incident.kpi_id)
        .order_by(KPISnapshot.snapshot_time.desc())
        .limit(1)
    )
    snapshot = snap_result.scalar_one_or_none()
    confidence_score = float(snapshot.confidence_score) if snapshot and snapshot.confidence_score else 0.0

    # Check LLM gate
    gate = await check_gate(confidence_score, incident_id, db)

    if not gate.allowed:
        return AbstentionResponse(
            abstained=True,
            confidence_score=gate.confidence,
            abstention_reason=gate.reason,
            data_quality_issues=[],
        ).model_dump()

    # Load drivers
    drv_result = await db.execute(
        select(Driver).where(Driver.incident_id == incident_id)
        .order_by(Driver.contribution_pct.desc())
    )
    drivers = drv_result.scalars().all()
    drivers_dicts = [
        {
            "driver_dimension": d.driver_dimension,
            "driver_value": d.driver_value,
            "contribution_pct": float(d.contribution_pct),
            "contribution_abs": float(d.contribution_abs),
            "analysis_method": d.analysis_method,
            "shap_value": float(d.shap_value) if d.shap_value else None,
            "method_count": d.method_count,
            "statistical_significance": float(d.statistical_significance) if d.statistical_significance else None,
        }
        for d in drivers
    ]

    # Load actions
    act_result = await db.execute(
        select(ActionRecommendation).where(ActionRecommendation.incident_id == incident_id)
    )
    actions = [
        {"action_text": a.action_text, "action_type": a.action_type, "owner_role": a.owner_role}
        for a in act_result.scalars().all()
    ]

    # Load evidence for SHAP and regression
    ev_result = await db.execute(select(Evidence).where(Evidence.incident_id == incident_id))
    evidence_list = ev_result.scalars().all()
    shap_data = {}
    regression_data = {}
    evidence_ids = []
    for e in evidence_list:
        evidence_ids.append(str(e.id))
        if e.evidence_type == "shap":
            shap_data = e.content_json
        elif e.evidence_type == "regression":
            regression_data = e.content_json

    incident_dict = {
        "kpi_id": incident.kpi_id,
        "pct_change": float(incident.pct_change),
        "abs_impact": float(incident.abs_impact),
        "movement_direction": incident.movement_direction,
        "period_start": incident.period_start.isoformat() if incident.period_start else None,
        "period_end": incident.period_end.isoformat() if incident.period_end else None,
    }

    confidence_dict = {
        "score": confidence_score,
        "components": {},
        "data_quality_issues": [],
    }

    # Select persona prompt
    if user_role in ("executive", "admin"):
        user_prompt = get_executive_prompt(incident_dict, drivers_dicts, confidence_dict, actions)
    elif user_role == "analyst":
        user_prompt = get_analyst_prompt(incident_dict, drivers_dicts, shap_data, regression_data, confidence_dict)
    elif user_role == "regional_manager":
        user_prompt = get_manager_prompt(incident_dict, drivers_dicts, confidence_dict, region or "Unknown")
    else:
        user_prompt = get_executive_prompt(incident_dict, drivers_dicts, confidence_dict, actions)

    # Call Claude
    response = call_claude(SYSTEM_PROMPT, user_prompt, purpose="narrative_generation")

    # Log LLM call to audit
    db.add(AuditLog(
        id=uuid.uuid4(),
        event_type="llm_call",
        resource_type="incident",
        resource_id=str(incident_id),
        llm_model=response.model,
        llm_input_tokens=response.input_tokens,
        llm_output_tokens=response.output_tokens,
        llm_cached_tokens=response.cache_read_tokens,
        llm_cost_usd=response.cost_usd,
        llm_purpose="narrative_generation",
        latency_ms=response.latency_ms,
        created_at=datetime.utcnow(),
    ))
    await db.commit()

    # Parse and validate
    try:
        parsed = json.loads(response.content)
        narrative = NarrativeResponse(**parsed)
        narrative.generated_by = response.model
        narrative.evidence_ids = evidence_ids
        return {
            "abstained": False,
            "confidence_score": confidence_score,
            "narrative": narrative.model_dump(),
            "llm_meta": {
                "model": response.model,
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "cached_tokens": response.cache_read_tokens,
                "cost_usd": response.cost_usd,
                "latency_ms": response.latency_ms,
            },
        }
    except (json.JSONDecodeError, Exception) as e:
        return {
            "abstained": False,
            "confidence_score": confidence_score,
            "narrative": {
                "headline": "Analysis complete",
                "explanation_paragraphs": [response.content],
                "key_drivers": [d["driver_value"] for d in drivers_dicts[:4]],
                "confidence_note": f"Confidence: {confidence_score:.0%}",
                "data_as_of": datetime.utcnow().isoformat(),
                "generated_by": response.model,
                "evidence_ids": evidence_ids,
            },
            "llm_meta": {
                "model": response.model,
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "cost_usd": response.cost_usd,
                "latency_ms": response.latency_ms,
            },
        }
