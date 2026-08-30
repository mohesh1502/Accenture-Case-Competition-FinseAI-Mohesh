"""Create, update, close incident records with deduplication."""
import uuid
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.incidents import Incident


async def create_or_update_incident(
    db: AsyncSession,
    kpi_id: str,
    pct_change: float,
    abs_impact: float,
    severity: str,
    direction: str,
    snapshot_id: uuid.UUID | None = None,
    scenario_tag: str | None = None,
) -> Incident:
    """Create new incident or update existing one if same KPI within 2h window."""
    cutoff = datetime.utcnow() - timedelta(hours=2)
    result = await db.execute(
        select(Incident).where(
            Incident.kpi_id == kpi_id,
            Incident.status.in_(["open", "investigating"]),
            Incident.detected_at >= cutoff,
        ).limit(1)
    )
    existing = result.scalar_one_or_none()

    if existing:
        existing.pct_change = pct_change
        existing.abs_impact = abs_impact
        existing.severity = severity
        existing.snapshot_id = snapshot_id
        await db.commit()
        return existing

    incident = Incident(
        id=uuid.uuid4(),
        kpi_id=kpi_id,
        detected_at=datetime.utcnow(),
        severity=severity,
        movement_direction=direction,
        pct_change=pct_change,
        abs_impact=abs_impact,
        status="open",
        snapshot_id=snapshot_id,
        scenario_tag=scenario_tag,
    )
    db.add(incident)
    await db.commit()
    return incident


async def close_incident(db: AsyncSession, incident_id: uuid.UUID):
    """Close an incident when KPI returns to normal."""
    await db.execute(
        update(Incident)
        .where(Incident.id == incident_id)
        .values(status="closed", resolved_at=datetime.utcnow())
    )
    await db.commit()
