"""
CRITICAL: LLM gate — enforces evidence-first principle.

Every gate decision is logged to audit_log regardless of outcome.
Gate conditions (ALL must pass):
  1. confidence_score >= 0.50
  2. At least 2 driver methods converged
  3. Evidence rows exist for this incident
"""
import uuid
from dataclasses import dataclass
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.drivers import Driver
from app.models.evidence import Evidence
from app.models.audit_log import AuditLog


@dataclass
class GateResult:
    allowed: bool
    reason: str
    confidence: float


async def check_gate(confidence: float, incident_id, db: AsyncSession) -> GateResult:
    """Check whether LLM narrative generation is allowed."""
    reasons = []

    # Check 1: Confidence threshold
    if confidence < 0.50:
        reasons.append(f"confidence={confidence:.2f} < 0.50 threshold")

    # Check 2: Driver method convergence
    result = await db.execute(
        select(Driver).where(Driver.incident_id == incident_id, Driver.method_count >= 2)
    )
    converged_drivers = result.scalars().all()
    if len(converged_drivers) < 1:
        reasons.append(f"no drivers with method_count >= 2 (need at least 1)")

    # Check 3: Evidence exists
    ev_count = await db.execute(
        select(func.count()).select_from(Evidence).where(Evidence.incident_id == incident_id)
    )
    evidence_count = ev_count.scalar() or 0
    if evidence_count < 1:
        reasons.append("no evidence rows found for this incident")

    allowed = len(reasons) == 0
    reason = "LLM generation allowed" if allowed else f"LLM BLOCKED: {'; '.join(reasons)}"

    # Log gate decision to audit_log
    db.add(AuditLog(
        id=uuid.uuid4(),
        event_type="llm_gate",
        resource_type="incident",
        resource_id=str(incident_id),
        extra_context={
            "allowed": allowed,
            "reason": reason,
            "confidence": confidence,
            "converged_driver_count": len(converged_drivers),
            "evidence_count": evidence_count,
        },
        created_at=datetime.utcnow(),
    ))
    await db.commit()

    return GateResult(allowed=allowed, reason=reason, confidence=confidence)
