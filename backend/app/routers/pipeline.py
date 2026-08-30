"""Pipeline admin router — trigger KPI computation, anomaly detection, and driver analysis."""
import uuid
import logging
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text, select, delete

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.kpi_snapshots import KPISnapshot
from app.models.kpi_definitions import KPIDefinition
from app.models.incidents import Incident
from app.models.drivers import Driver
from app.models.evidence import Evidence

from analytics.pipeline.kpi_calculator import run_all_kpis, CALCULATORS
from analytics.detection.incident_manager import create_or_update_incident
from analytics.drivers.driver_orchestrator import orchestrate
from analytics.confidence.confidence_aggregator import aggregate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/pipeline", tags=["pipeline"])


async def _get_data_range(db: AsyncSession):
    """Find actual date range of orders in the database."""
    result = await db.execute(text("SELECT MAX(order_date) FROM orders WHERE is_cancelled = false"))
    max_date = result.scalar()
    if not max_date:
        return None, None
    end = max_date
    start = end - timedelta(days=7)
    return start, end


async def run_pipeline(db: AsyncSession, region: str = None):
    """Full pipeline: compute KPIs → detect anomalies → analyze drivers → score confidence.

    Returns a summary dict of what was computed.
    """
    # 1. Find actual data range
    data_end_result = await db.execute(
        text("SELECT MAX(order_date) FROM orders WHERE is_cancelled = false")
    )
    data_end = data_end_result.scalar()
    if not data_end:
        return {"error": "No order data found"}

    # Use 7-day window as current period, prior 7 days as comparison
    end = data_end
    start = end - timedelta(days=7)
    prior_start = start - timedelta(days=7)

    # 2. Compute all 5 KPIs
    now = datetime.utcnow()
    kpi_results = []
    snapshot_ids = {}

    for kpi_id, calc_fn in CALCULATORS.items():
        kpi_result = await calc_fn(db, start=start, end=end, region=region)
        kpi_results.append(kpi_result)

        snap_id = uuid.uuid4()
        db.add(KPISnapshot(
            id=snap_id,
            kpi_id=kpi_id,
            snapshot_time=now,
            grain=kpi_result.grain,
            region=region,
            value=kpi_result.value,
            comparison_value=kpi_result.comparison_value,
            pct_change=kpi_result.pct_change,
            abs_change=kpi_result.abs_change,
            is_anomaly=abs(kpi_result.pct_change or 0) > 0.05,
            computed_by="sql",
        ))
        snapshot_ids[kpi_id] = snap_id

    await db.commit()

    # 3. Detect anomalies and create incidents
    incidents_created = []
    for kpi_result in kpi_results:
        pct = kpi_result.pct_change
        if pct is None:
            continue

        # Check against KPI definition's material threshold
        kpi_def_result = await db.execute(
            select(KPIDefinition).where(KPIDefinition.kpi_id == kpi_result.kpi_id)
        )
        kpi_def = kpi_def_result.scalar_one_or_none()
        threshold = float(kpi_def.material_threshold_pct) if kpi_def else 0.05

        if abs(pct) > threshold:
            severity = "low"
            if abs(pct) > 0.20:
                severity = "critical"
            elif abs(pct) > 0.10:
                severity = "high"
            elif abs(pct) > 0.05:
                severity = "medium"

            direction = "down" if pct < 0 else "up"
            incident = await create_or_update_incident(
                db,
                kpi_id=kpi_result.kpi_id,
                pct_change=pct,
                abs_impact=kpi_result.abs_change or 0,
                severity=severity,
                direction=direction,
                snapshot_id=snapshot_ids.get(kpi_result.kpi_id),
            )
            # Set period boundaries for driver analysis
            incident.period_start = start
            incident.period_end = end
            await db.commit()
            incidents_created.append(incident)

    # 4. Run driver analysis on each incident
    driver_results = []
    for incident in incidents_created:
        try:
            result = await orchestrate(db, incident)
            driver_results.append({
                "incident_id": str(incident.id),
                "kpi_id": incident.kpi_id,
                "drivers_found": len(result.drivers),
                "evidence_count": result.evidence_count,
            })
        except Exception as e:
            logger.warning(f"Driver analysis failed for {incident.kpi_id}: {e}")
            driver_results.append({
                "incident_id": str(incident.id),
                "kpi_id": incident.kpi_id,
                "error": str(e),
            })

    # 5. Compute confidence scores and update snapshots
    for kpi_result in kpi_results:
        try:
            # Count methods that found drivers for this KPI
            method_count = 1
            for dr in driver_results:
                if dr.get("kpi_id") == kpi_result.kpi_id and dr.get("drivers_found", 0) > 0:
                    method_count = 3  # multiple methods converged

            conf = await aggregate(db, kpi_result.kpi_id, method_count=method_count)

            # Update the snapshot with confidence score
            snap_id = snapshot_ids[kpi_result.kpi_id]
            snap_result = await db.execute(
                select(KPISnapshot).where(KPISnapshot.id == snap_id)
            )
            snap = snap_result.scalar_one_or_none()
            if snap:
                snap.confidence_score = conf.score
            await db.commit()
        except Exception as e:
            logger.warning(f"Confidence scoring failed for {kpi_result.kpi_id}: {e}")

    return {
        "status": "complete",
        "data_range": {"start": start.isoformat(), "end": end.isoformat()},
        "kpis_computed": len(kpi_results),
        "kpi_values": {r.kpi_id: {"value": r.value, "pct_change": r.pct_change} for r in kpi_results},
        "incidents_created": len(incidents_created),
        "driver_analysis": driver_results,
    }


@router.post("/run")
async def run_pipeline_endpoint(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger the full analytics pipeline: KPIs → anomalies → drivers → confidence."""
    result = await run_pipeline(db)
    return result
