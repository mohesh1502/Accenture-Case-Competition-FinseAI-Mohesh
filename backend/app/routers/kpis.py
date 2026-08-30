"""KPI snapshots, history, and incidents router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.kpi_snapshots import KPISnapshot
from app.models.kpi_definitions import KPIDefinition
from app.models.incidents import Incident
from app.security.row_level_filter import get_region_filter
from typing import List
import uuid

router = APIRouter(prefix="/kpis", tags=["kpis"])


@router.get("")
async def list_kpis(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(KPIDefinition).where(KPIDefinition.is_active == True))
    definitions = result.scalars().all()

    kpis = []
    for kpi_def in definitions:
        snap_result = await db.execute(
            select(KPISnapshot)
            .where(KPISnapshot.kpi_id == kpi_def.kpi_id)
            .order_by(desc(KPISnapshot.snapshot_time))
            .limit(1)
        )
        latest = snap_result.scalar_one_or_none()
        kpis.append({
            "kpi_id": kpi_def.kpi_id,
            "display_name": kpi_def.display_name,
            "description": kpi_def.description,
            "latest_value": float(latest.value) if latest else None,
            "pct_change": float(latest.pct_change) if latest and latest.pct_change else None,
            "is_anomaly": latest.is_anomaly if latest else False,
            "confidence_score": float(latest.confidence_score) if latest and latest.confidence_score else None,
            "snapshot_time": latest.snapshot_time.isoformat() if latest else None,
        })
    return kpis


@router.get("/incidents")
async def list_incidents(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Incident)
        .where(Incident.status.in_(["open", "investigating"]))
        .order_by(desc(Incident.detected_at))
    )
    incidents = result.scalars().all()
    return [
        {
            "id": str(i.id),
            "kpi_id": i.kpi_id,
            "detected_at": i.detected_at.isoformat(),
            "severity": i.severity,
            "movement_direction": i.movement_direction,
            "pct_change": float(i.pct_change),
            "abs_impact": float(i.abs_impact),
            "status": i.status,
            "scenario_tag": i.scenario_tag,
        }
        for i in incidents
    ]


@router.get("/incidents/{incident_id}")
async def get_incident(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return {
        "id": str(incident.id),
        "kpi_id": incident.kpi_id,
        "detected_at": incident.detected_at.isoformat(),
        "severity": incident.severity,
        "movement_direction": incident.movement_direction,
        "pct_change": float(incident.pct_change),
        "abs_impact": float(incident.abs_impact),
        "status": incident.status,
        "period_start": incident.period_start.isoformat() if incident.period_start else None,
        "period_end": incident.period_end.isoformat() if incident.period_end else None,
        "scenario_tag": incident.scenario_tag,
    }


@router.get("/{kpi_id}/history")
async def kpi_history(
    kpi_id: str,
    grain: str = "daily",
    limit: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(KPISnapshot)
        .where(KPISnapshot.kpi_id == kpi_id, KPISnapshot.grain == grain)
        .order_by(desc(KPISnapshot.snapshot_time))
        .limit(limit)
    )
    snapshots = result.scalars().all()
    return [
        {
            "snapshot_time": s.snapshot_time.isoformat(),
            "value": float(s.value),
            "pct_change": float(s.pct_change) if s.pct_change else None,
            "is_anomaly": s.is_anomaly,
            "anomaly_score": float(s.anomaly_score) if s.anomaly_score else None,
            "confidence_score": float(s.confidence_score) if s.confidence_score else None,
        }
        for s in reversed(snapshots)
    ]
