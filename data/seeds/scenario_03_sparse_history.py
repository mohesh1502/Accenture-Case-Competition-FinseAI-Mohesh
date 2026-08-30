"""
Scenario 03: Sparse History KPI
  - New product launched 8 days ago
  - sample_size_scorer returns 0.27 (insufficient history)
  - System uses peer/category benchmarks
  - UI shows: "Confidence limited: benchmarked against Electronics > Audio peers"
"""
import uuid
from datetime import datetime, date, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select
from app.models.orders import Order
from app.models.inventory import Inventory
from app.models.kpi_snapshots import KPISnapshot
from app.models.incidents import Incident
from app.models.drivers import Driver
from app.models.evidence import Evidence
from app.models.action_recommendations import ActionRecommendation
from app.models.feedback import Feedback

SCENARIO_TAG = "scenario_03"
LAUNCH_DATE = date.today() - timedelta(days=8)
NEW_PRODUCT_ID = "NEW-PROD-AUDIO-001"


async def seed_scenario_03(db: AsyncSession):
    await _clear_scenario(db)
    now = datetime.utcnow()

    # 8 days of order data for new product
    orders = []
    for day_offset in range(8):
        order_date = datetime.combine(LAUNCH_DATE + timedelta(days=day_offset), datetime.min.time().replace(hour=14))
        orders.append(Order(
            id=uuid.uuid4(),
            order_id=f"S03-{uuid.uuid4().hex[:12]}",
            order_date=order_date,
            region="East",
            channel="web",
            device_type="desktop",
            product_id=NEW_PRODUCT_ID,
            product_category="electronics",
            quantity=1,
            unit_price=299.99,
            cogs=180.00,
            discount_amount=0.0,
            revenue=299.99,
            gross_margin=119.99,
            customer_id=f"CUST-{uuid.uuid4().hex[:8]}",
            is_new_customer=True,
            is_cancelled=False,
            scenario_tag=SCENARIO_TAG,
            ingested_at=now,
            source_batch_id=uuid.uuid4(),
        ))

    db.add_all(orders)

    # Inventory record with launch_date
    db.add(Inventory(
        id=uuid.uuid4(),
        snapshot_date=date.today(),
        product_id=NEW_PRODUCT_ID,
        product_name="WaveSound Pro Headphones",
        product_category="electronics",
        region="East",
        warehouse_id="WH-EAS-01",
        quantity_on_hand=250,
        quantity_reserved=8,
        reorder_point=50,
        is_stockout=False,
        days_of_supply=31.2,
        launch_date=LAUNCH_DATE,
        scenario_tag=SCENARIO_TAG,
        ingested_at=now,
        source_batch_id=uuid.uuid4(),
    ))

    # KPI snapshot with low confidence due to sparse history
    db.add(KPISnapshot(
        id=uuid.uuid4(),
        kpi_id="revenue",
        snapshot_time=now,
        grain="daily",
        value=299.99 * 8,
        comparison_value=None,  # No prior period
        pct_change=None,
        abs_change=None,
        is_anomaly=False,
        anomaly_score=None,
        confidence_score=0.52,  # Above abstention but peer-benchmarked caveat
        computed_by="sql",
        scenario_tag=SCENARIO_TAG,
    ))

    incident = Incident(
        id=uuid.uuid4(),
        kpi_id="revenue",
        detected_at=now,
        severity="low",
        movement_direction="up",
        pct_change=0.0,
        abs_impact=0.0,
        status="open",
        scenario_tag=SCENARIO_TAG,
    )
    db.add(incident)
    await db.commit()
    print(f"  [S03] Sparse history: {len(orders)} orders for new product over 8 days")


async def _clear_scenario(db: AsyncSession):
    incident_ids = select(Incident.id).where(Incident.scenario_tag == SCENARIO_TAG)
    for child_model in [Feedback, ActionRecommendation, Evidence]:
        await db.execute(delete(child_model).where(child_model.incident_id.in_(incident_ids)))
    await db.execute(delete(Driver).where(Driver.incident_id.in_(incident_ids)))
    for model in [Order, Inventory, KPISnapshot, Incident]:
        await db.execute(delete(model).where(model.scenario_tag == SCENARIO_TAG))
    await db.commit()
