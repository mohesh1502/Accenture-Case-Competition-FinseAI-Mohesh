"""Insights router — LLM-gated narratives and action recommendations."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.incidents import Incident
from app.models.action_recommendations import ActionRecommendation
import uuid

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/{incident_id}/actions")
async def get_actions(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ActionRecommendation)
        .where(ActionRecommendation.incident_id == incident_id)
        .order_by(ActionRecommendation.priority_score.desc())
    )
    actions = result.scalars().all()
    return [
        {
            "id": str(a.id),
            "lever": a.lever,
            "action_text": a.action_text,
            "action_type": a.action_type,
            "owner_role": a.owner_role,
            "priority_score": float(a.priority_score),
            "monitoring_kpis": a.monitoring_kpis,
            "generated_by": a.generated_by,
        }
        for a in actions
    ]


@router.get("/{incident_id}/narrative")
async def get_narrative(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Returns LLM-generated narrative, gated by confidence score."""
    from app.models.kpi_snapshots import KPISnapshot
    from app.models.drivers import Driver

    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    # Get latest snapshot confidence
    snap_result = await db.execute(
        select(KPISnapshot)
        .where(KPISnapshot.kpi_id == incident.kpi_id)
        .order_by(KPISnapshot.snapshot_time.desc())
        .limit(1)
    )
    snapshot = snap_result.scalar_one_or_none()
    confidence = float(snapshot.confidence_score) if snapshot and snapshot.confidence_score else 0.0

    if confidence < 0.50:
        return {
            "abstained": True,
            "confidence_score": confidence,
            "abstention_reason": "Confidence score below threshold (0.50). Root cause attribution withheld pending data quality improvement.",
            "narrative": None,
        }

    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
    from llm.narrative_generator import generate_narrative
    try:
        narrative = await generate_narrative(incident_id, current_user.role, db, region=current_user.region)
        return {"abstained": False, "confidence_score": confidence, **narrative}
    except Exception as e:
        return {"abstained": False, "confidence_score": confidence, "narrative": None, "error": str(e)}


@router.get("/{incident_id}/story")
async def get_story(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Combined: narrative + actions + evidence summary."""
    narrative_data = await get_narrative(incident_id, db=db, current_user=current_user)
    actions_data = await get_actions(incident_id, db=db, current_user=current_user)
    return {**narrative_data, "actions": actions_data}
