"""
Master seeder — orchestrates all seed scripts.
Uses real Olist Brazilian e-commerce data from:
  D:/plan_placement_December/New folder/
"""
import asyncio
import sys
import os

# Ensure backend is on path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import text, delete, select
from app.config import settings
from app.models import *  # register all models

from data.seeds.base_data_generator import seed_base_data
from data.seeds.scenario_01_revenue_drop import seed_scenario_01
from data.seeds.scenario_02_low_confidence import seed_scenario_02
from data.seeds.scenario_03_sparse_history import seed_scenario_03
from data.seeds.scenario_04_rbac_demo import seed_scenario_04
from data.seeds.seed_users import seed_users
from data.seeds.seed_kpi_definitions import seed_kpi_definitions

DATA_DIR = "D:/plan_placement_December/New folder"

engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def run_all():
    async with AsyncSessionLocal() as db:
        print("Seeding users...")
        await seed_users(db)
        print("Seeding KPI definitions...")
        await seed_kpi_definitions(db)
        print("Seeding base data from Olist dataset...")
        await seed_base_data(db, DATA_DIR)
        print("Seeding scenario 02 (low confidence)...")
        await seed_scenario_02(db)
        print("Seeding scenario 03 (sparse history)...")
        await seed_scenario_03(db)
        print("Seeding scenario 04 (RBAC demo)...")
        await seed_scenario_04(db)
        print("All seeds complete.")


async def activate_scenario(scenario_id: str, db: AsyncSession):
    """Called from /scenarios/{id}/activate endpoint."""
    if scenario_id == "scenario_01":
        await seed_scenario_01(db)
    elif scenario_id == "scenario_02":
        await seed_scenario_02(db)
    elif scenario_id == "scenario_03":
        await seed_scenario_03(db)
    elif scenario_id == "scenario_04":
        await seed_scenario_04(db)


async def reset_to_baseline(db: AsyncSession):
    """Reset scenario-tagged data, re-run base seed."""
    from app.models.orders import Order
    from app.models.web_analytics import WebAnalytics
    from app.models.inventory import Inventory
    from app.models.marketing import MarketingSpend
    from app.models.incidents import Incident
    from app.models.kpi_snapshots import KPISnapshot
    from app.models.drivers import Driver
    from app.models.evidence import Evidence
    from app.models.action_recommendations import ActionRecommendation
    from app.models.feedback import Feedback

    # Delete children of scenario incidents first (FK constraints)
    incident_ids = select(Incident.id).where(Incident.scenario_tag.isnot(None))
    for child_model in [Feedback, ActionRecommendation, Evidence]:
        await db.execute(delete(child_model).where(child_model.incident_id.in_(incident_ids)))
    await db.execute(delete(Driver).where(Driver.incident_id.in_(incident_ids)))
    # Now safe to delete scenario-tagged rows
    for model in [KPISnapshot, Incident, Order, WebAnalytics, Inventory, MarketingSpend]:
        await db.execute(delete(model).where(model.scenario_tag.isnot(None)))
    await db.commit()
    await seed_base_data(db, DATA_DIR)


if __name__ == "__main__":
    asyncio.run(run_all())
