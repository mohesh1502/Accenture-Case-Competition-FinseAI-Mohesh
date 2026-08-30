"""
Scenario 02: Low Confidence / Abstention
  - Orders data last_ingested_at set to 6h ago (SLA = 30 min → stale)
  - Web analytics shows conflicting conversion rate
  - Inventory null_rate = 34%
  - Expected: confidence_score < 0.50, LLM gate blocks narrative
"""
import uuid
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select
from app.models.data_source_status import DataSourceStatus
from app.models.incidents import Incident
from app.models.kpi_snapshots import KPISnapshot
from app.models.drivers import Driver
from app.models.evidence import Evidence
from app.models.action_recommendations import ActionRecommendation
from app.models.feedback import Feedback

SCENARIO_TAG = "scenario_02"


async def seed_scenario_02(db: AsyncSession):
    await _clear_scenario(db)
    now = datetime.utcnow()

    # Mark orders as stale (6h ago, SLA = 30 min)
    stale_time = now - timedelta(hours=6)
    for source in ["orders", "web_analytics", "inventory"]:
        sla = 30 if source == "orders" else (60 if source == "web_analytics" else 1440)
        staleness = int((now - stale_time).total_seconds() / 60)
        db.add(DataSourceStatus(
            id=uuid.uuid4(),
            source_name=source,
            last_ingested_at=stale_time,
            expected_next_at=stale_time + timedelta(minutes=sla),
            sla_minutes=sla,
            is_stale=True,
            staleness_minutes=staleness,
            record_count_last_batch=500,
            null_rate_pct=0.34 if source == "inventory" else 0.002,
            duplicate_rate_pct=0.0,
            range_violation_count=12 if source == "web_analytics" else 0,
            scenario_tag=SCENARIO_TAG,
            checked_at=now,
        ))

    # Create KPI snapshot with very low confidence
    db.add(KPISnapshot(
        id=uuid.uuid4(),
        kpi_id="conversion_rate",
        snapshot_time=now,
        grain="daily",
        value=0.031,  # conflicting: orders imply 0.031, web analytics says 0.062
        comparison_value=0.048,
        pct_change=-0.354,
        abs_change=-0.017,
        is_anomaly=True,
        anomaly_score=3.2,
        confidence_score=0.38,  # BELOW 0.50 threshold → abstention
        computed_by="sql",
        scenario_tag=SCENARIO_TAG,
    ))

    # Create an open incident for this scenario
    incident = Incident(
        id=uuid.uuid4(),
        kpi_id="conversion_rate",
        detected_at=now,
        severity="medium",
        movement_direction="down",
        pct_change=-0.354,
        abs_impact=0.0,
        status="open",
        scenario_tag=SCENARIO_TAG,
    )
    db.add(incident)
    await db.commit()
    print(f"  [S02] Stale sources seeded, low-confidence snapshot created (score=0.38)")


async def _clear_scenario(db: AsyncSession):
    incident_ids = select(Incident.id).where(Incident.scenario_tag == SCENARIO_TAG)
    for child_model in [Feedback, ActionRecommendation, Evidence]:
        await db.execute(delete(child_model).where(child_model.incident_id.in_(incident_ids)))
    await db.execute(delete(Driver).where(Driver.incident_id.in_(incident_ids)))
    for model in [DataSourceStatus, KPISnapshot, Incident]:
        await db.execute(delete(model).where(model.scenario_tag == SCENARIO_TAG))
    await db.commit()
