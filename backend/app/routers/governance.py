"""Governance router — KPI contracts, data source freshness, lineage."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.kpi_definitions import KPIDefinition
from app.models.data_source_status import DataSourceStatus

router = APIRouter(prefix="/governance", tags=["governance"])


@router.get("/definitions")
async def list_definitions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(KPIDefinition).where(KPIDefinition.is_active == True))
    defs = result.scalars().all()
    return [
        {
            "kpi_id": d.kpi_id,
            "display_name": d.display_name,
            "description": d.description,
            "formula_sql": d.formula_sql,
            "owner_team": d.owner_team,
            "freshness_sla_minutes": d.freshness_sla_minutes,
            "material_threshold_pct": float(d.material_threshold_pct),
            "drivers": d.drivers,
            "access_roles": d.access_roles,
        }
        for d in defs
    ]


@router.get("/definitions/{kpi_id}")
async def get_definition(
    kpi_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(KPIDefinition).where(KPIDefinition.kpi_id == kpi_id))
    kpi_def = result.scalar_one_or_none()
    if not kpi_def:
        raise HTTPException(status_code=404, detail="KPI definition not found")
    return {
        "kpi_id": kpi_def.kpi_id,
        "display_name": kpi_def.display_name,
        "description": kpi_def.description,
        "formula_sql": kpi_def.formula_sql,
        "grain_default": kpi_def.grain_default,
        "numerator_source": kpi_def.numerator_source,
        "denominator_source": kpi_def.denominator_source,
        "owner_team": kpi_def.owner_team,
        "owner_contact": kpi_def.owner_contact,
        "freshness_sla_minutes": kpi_def.freshness_sla_minutes,
        "material_threshold_pct": float(kpi_def.material_threshold_pct),
        "statistical_threshold_sigma": float(kpi_def.statistical_threshold_sigma),
        "drivers": kpi_def.drivers,
        "access_roles": kpi_def.access_roles,
    }


@router.get("/sources")
async def list_sources(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Latest status per source
    result = await db.execute(
        select(DataSourceStatus).order_by(desc(DataSourceStatus.checked_at))
    )
    statuses = result.scalars().all()
    seen = {}
    for s in statuses:
        if s.source_name not in seen:
            seen[s.source_name] = {
                "source_name": s.source_name,
                "last_ingested_at": s.last_ingested_at.isoformat() if s.last_ingested_at else None,
                "sla_minutes": s.sla_minutes,
                "is_stale": s.is_stale,
                "staleness_minutes": s.staleness_minutes,
                "null_rate_pct": float(s.null_rate_pct),
                "record_count_last_batch": s.record_count_last_batch,
                "checked_at": s.checked_at.isoformat(),
            }
    return list(seen.values())
