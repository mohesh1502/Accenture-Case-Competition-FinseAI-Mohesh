import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit_log import AuditLog


async def write_audit_event(
    db: AsyncSession,
    event_type: str,
    user_id: uuid.UUID | None = None,
    session_id: str | None = None,
    resource_type: str | None = None,
    resource_id: str | None = None,
    request_path: str | None = None,
    http_method: str | None = None,
    response_status: int | None = None,
    llm_model: str | None = None,
    llm_input_tokens: int | None = None,
    llm_output_tokens: int | None = None,
    llm_cached_tokens: int | None = None,
    llm_cost_usd: float | None = None,
    llm_purpose: str | None = None,
    latency_ms: int | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
    extra_context: dict | None = None,
) -> AuditLog:
    entry = AuditLog(
        id=uuid.uuid4(),
        user_id=user_id,
        session_id=session_id,
        event_type=event_type,
        resource_type=resource_type,
        resource_id=resource_id,
        request_path=request_path,
        http_method=http_method,
        response_status=response_status,
        llm_model=llm_model,
        llm_input_tokens=llm_input_tokens,
        llm_output_tokens=llm_output_tokens,
        llm_cached_tokens=llm_cached_tokens,
        llm_cost_usd=llm_cost_usd,
        llm_purpose=llm_purpose,
        latency_ms=latency_ms,
        ip_address=ip_address,
        user_agent=user_agent,
        extra_context=extra_context,
        created_at=datetime.utcnow(),
    )
    db.add(entry)
    await db.commit()
    return entry
