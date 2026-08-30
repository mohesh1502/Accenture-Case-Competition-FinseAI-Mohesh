"""
Scenario 04: Role-Based Security Demo
  - Revenue anomaly only in East region
  - West Manager: sees no anomaly, KPI shows baseline
  - West Manager attempting East data → audit_log records data_access_blocked
  - East Manager: sees the anomaly prominently
"""
import uuid
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select
from app.models.orders import Order
from app.models.incidents import Incident
from app.models.kpi_snapshots import KPISnapshot
from app.models.drivers import Driver
from app.models.evidence import Evidence
from app.models.action_recommendations import ActionRecommendation
from app.models.feedback import Feedback

SCENARIO_TAG = "scenario_04"


async def seed_scenario_04(db: AsyncSession):
    await _clear_scenario(db)
    now = datetime.utcnow()

    # Inject anomalous orders ONLY in East region (last 3 days)
    today = datetime.utcnow().date()
    orders = []
    for day_offset in range(3):
        day = datetime.combine(today - timedelta(days=day_offset), datetime.min.time().replace(hour=10))
        for i in range(5):  # intentionally few orders — anomaly by absence
            orders.append(Order(
                id=uuid.uuid4(),
                order_id=f"S04-{uuid.uuid4().hex[:12]}",
                order_date=day,
                region="East",
                channel="web",
                device_type="desktop",
                product_id=f"PROD-{i:04d}",
                product_category="electronics",
                quantity=1,
                unit_price=150.00,
                cogs=90.00,
                discount_amount=0.0,
                revenue=150.00,
                gross_margin=60.00,
                customer_id=f"CUST-E{i:04d}",
                is_new_customer=False,
                is_cancelled=False,
                scenario_tag=SCENARIO_TAG,
                ingested_at=now,
                source_batch_id=uuid.uuid4(),
            ))

    db.add_all(orders)

    # East KPI snapshot shows anomaly
    db.add(KPISnapshot(
        id=uuid.uuid4(),
        kpi_id="revenue",
        snapshot_time=now,
        grain="daily",
        region="East",
        value=2250.0,       # much lower than expected ~18000
        comparison_value=18000.0,
        pct_change=-0.875,
        abs_change=-15750.0,
        is_anomaly=True,
        anomaly_score=4.8,
        confidence_score=0.88,
        computed_by="sql",
        scenario_tag=SCENARIO_TAG,
    ))

    # West KPI snapshot — baseline (no anomaly)
    db.add(KPISnapshot(
        id=uuid.uuid4(),
        kpi_id="revenue",
        snapshot_time=now,
        grain="daily",
        region="West",
        value=19200.0,
        comparison_value=18900.0,
        pct_change=0.016,
        abs_change=300.0,
        is_anomaly=False,
        anomaly_score=0.3,
        confidence_score=0.92,
        computed_by="sql",
        scenario_tag=SCENARIO_TAG,
    ))

    # Incident only for East
    incident = Incident(
        id=uuid.uuid4(),
        kpi_id="revenue",
        detected_at=now,
        severity="critical",
        movement_direction="down",
        pct_change=-0.875,
        abs_impact=-15750.0,
        status="open",
        scenario_tag=SCENARIO_TAG,
    )
    db.add(incident)
    await db.commit()
    print(f"  [S04] East region revenue anomaly seeded; West baseline normal")


async def _clear_scenario(db: AsyncSession):
    incident_ids = select(Incident.id).where(Incident.scenario_tag == SCENARIO_TAG)
    for child_model in [Feedback, ActionRecommendation, Evidence]:
        await db.execute(delete(child_model).where(child_model.incident_id.in_(incident_ids)))
    await db.execute(delete(Driver).where(Driver.incident_id.in_(incident_ids)))
    for model in [Order, KPISnapshot, Incident]:
        await db.execute(delete(model).where(model.scenario_tag == SCENARIO_TAG))
    await db.commit()
