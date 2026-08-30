"""Telemetry & audit router."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.audit_log import AuditLog
from datetime import datetime, timedelta

router = APIRouter(prefix="/telemetry", tags=["telemetry"])


@router.get("/summary")
async def telemetry_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    since = datetime.utcnow() - timedelta(hours=24)
    result = await db.execute(
        select(AuditLog).where(AuditLog.created_at >= since)
    )
    entries = result.scalars().all()
    llm_entries = [e for e in entries if e.llm_model]
    total_cost = sum(float(e.llm_cost_usd or 0) for e in llm_entries)
    avg_latency = (sum(e.latency_ms or 0 for e in entries) / len(entries)) if entries else 0

    return {
        "period": "last_24h",
        "total_requests": len(entries),
        "llm_calls": len(llm_entries),
        "total_llm_cost_usd": round(total_cost, 6),
        "avg_latency_ms": round(avg_latency, 1),
        "total_input_tokens": sum(e.llm_input_tokens or 0 for e in llm_entries),
        "total_output_tokens": sum(e.llm_output_tokens or 0 for e in llm_entries),
        "total_cached_tokens": sum(e.llm_cached_tokens or 0 for e in llm_entries),
    }


@router.get("/llm-calls")
async def llm_calls(
    limit: int = Query(50, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AuditLog)
        .where(AuditLog.llm_model.isnot(None))
        .order_by(desc(AuditLog.created_at))
        .limit(limit)
    )
    entries = result.scalars().all()
    return [
        {
            "id": str(e.id),
            "llm_model": e.llm_model,
            "llm_purpose": e.llm_purpose,
            "input_tokens": e.llm_input_tokens,
            "output_tokens": e.llm_output_tokens,
            "cached_tokens": e.llm_cached_tokens,
            "cost_usd": float(e.llm_cost_usd) if e.llm_cost_usd else None,
            "latency_ms": e.latency_ms,
            "created_at": e.created_at.isoformat(),
        }
        for e in entries
    ]


@router.get("/audit")
async def audit_trail(
    event_type: str | None = None,
    limit: int = Query(100, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit)
    if event_type:
        query = query.where(AuditLog.event_type == event_type)
    result = await db.execute(query)
    entries = result.scalars().all()
    return [
        {
            "id": str(e.id),
            "event_type": e.event_type,
            "user_id": str(e.user_id) if e.user_id else None,
            "resource_type": e.resource_type,
            "resource_id": e.resource_id,
            "latency_ms": e.latency_ms,
            "created_at": e.created_at.isoformat(),
            "extra_context": e.extra_context,
        }
        for e in entries
    ]
