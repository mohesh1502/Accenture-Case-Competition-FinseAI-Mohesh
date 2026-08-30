"""Investigation router — drivers, SHAP, segments."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.drivers import Driver
from app.models.evidence import Evidence
from app.models.incidents import Incident
import uuid

router = APIRouter(prefix="/investigation", tags=["investigation"])


@router.get("/{incident_id}/drivers")
async def get_drivers(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Driver).where(Driver.incident_id == incident_id)
        .order_by(Driver.contribution_pct.desc())
    )
    drivers = result.scalars().all()
    return [
        {
            "id": str(d.id),
            "driver_dimension": d.driver_dimension,
            "driver_value": d.driver_value,
            "contribution_pct": float(d.contribution_pct),
            "contribution_abs": float(d.contribution_abs),
            "analysis_method": d.analysis_method,
            "confidence_contribution": float(d.confidence_contribution) if d.confidence_contribution else None,
            "shap_value": float(d.shap_value) if d.shap_value else None,
            "method_count": d.method_count,
        }
        for d in drivers
    ]


@router.get("/{incident_id}/evidence")
async def get_evidence(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Evidence).where(Evidence.incident_id == incident_id)
    )
    evidence_list = result.scalars().all()
    return [
        {
            "id": str(e.id),
            "evidence_type": e.evidence_type,
            "title": e.title,
            "content_json": e.content_json,
            "method_label": e.method_label,
            "source_tables": e.source_tables,
            "computed_at": e.computed_at.isoformat(),
        }
        for e in evidence_list
    ]


@router.get("/{incident_id}/shap")
async def get_shap(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # First check Evidence table for stored SHAP results (from orchestrator)
    ev_result = await db.execute(
        select(Evidence)
        .where(Evidence.incident_id == incident_id, Evidence.evidence_type == "shap")
        .order_by(Evidence.computed_at.desc())
        .limit(1)
    )
    shap_evidence = ev_result.scalar_one_or_none()
    if shap_evidence and shap_evidence.content_json:
        data = shap_evidence.content_json
        if data.get("features"):
            return {
                "features": data["features"],
                "shap_values": data["shap_values"],
                "base_value": data.get("base_value", 0.0),
            }

    # Fallback: check Driver table for individual shap_values
    result = await db.execute(
        select(Driver)
        .where(Driver.incident_id == incident_id, Driver.shap_value.isnot(None))
        .order_by(Driver.shap_value.desc())
    )
    drivers = result.scalars().all()
    return {
        "features": [d.driver_value for d in drivers],
        "shap_values": [float(d.shap_value) for d in drivers],
        "base_value": 0.0,
    }


@router.get("/{incident_id}/segments")
async def get_segments(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Evidence)
        .where(Evidence.incident_id == incident_id, Evidence.evidence_type == "segmentation")
    )
    evidence = result.scalar_one_or_none()
    if not evidence:
        return {"segments": []}
    return evidence.content_json
