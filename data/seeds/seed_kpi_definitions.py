"""Seed KPI semantic contract definitions into the database."""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.kpi_definitions import KPIDefinition

KPI_DEFINITIONS = [
    {
        "kpi_id": "revenue",
        "display_name": "Total Revenue",
        "description": "Sum of all recognized order revenue net of discounts",
        "formula_sql": "SUM(quantity * unit_price - discount_amount) FROM orders WHERE is_cancelled = false",
        "grain_default": "daily",
        "numerator_source": "orders",
        "denominator_source": None,
        "owner_team": "Finance",
        "owner_contact": "finance-analytics@demo.com",
        "freshness_sla_minutes": 30,
        "material_threshold_pct": 0.05,
        "statistical_threshold_sigma": 2.5,
        "drivers": [
            {"dimension": "channel", "weight": 0.35},
            {"dimension": "device_type", "weight": 0.25},
            {"dimension": "marketing_spend", "weight": 0.20},
            {"dimension": "inventory_fill_rate", "weight": 0.20},
        ],
        "access_roles": {
            "executive": None,
            "analyst": None,
            "regional_manager": "region = :user_region",
        },
    },
    {
        "kpi_id": "orders",
        "display_name": "Order Count",
        "description": "Total number of completed orders",
        "formula_sql": "COUNT(DISTINCT order_id) FROM orders WHERE is_cancelled = false",
        "grain_default": "daily",
        "numerator_source": "orders",
        "denominator_source": None,
        "owner_team": "Operations",
        "owner_contact": "ops@demo.com",
        "freshness_sla_minutes": 30,
        "material_threshold_pct": 0.05,
        "statistical_threshold_sigma": 2.5,
        "drivers": [
            {"dimension": "channel", "weight": 0.40},
            {"dimension": "region", "weight": 0.30},
            {"dimension": "product_category", "weight": 0.30},
        ],
        "access_roles": {
            "executive": None,
            "analyst": None,
            "regional_manager": "region = :user_region",
        },
    },
    {
        "kpi_id": "conversion_rate",
        "display_name": "Conversion Rate",
        "description": "Ratio of sessions that resulted in a purchase",
        "formula_sql": "SUM(conversions)::float / NULLIF(SUM(sessions), 0) FROM web_analytics",
        "grain_default": "daily",
        "numerator_source": "web_analytics",
        "denominator_source": "web_analytics",
        "owner_team": "Growth",
        "owner_contact": "growth@demo.com",
        "freshness_sla_minutes": 60,
        "material_threshold_pct": 0.02,
        "statistical_threshold_sigma": 2.0,
        "drivers": [
            {"dimension": "device_type", "weight": 0.40},
            {"dimension": "channel", "weight": 0.35},
            {"dimension": "region", "weight": 0.25},
        ],
        "access_roles": {
            "executive": None,
            "analyst": None,
            "regional_manager": "region = :user_region",
        },
    },
    {
        "kpi_id": "aov",
        "display_name": "Average Order Value",
        "description": "Average revenue per completed order",
        "formula_sql": "SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0) FROM orders WHERE is_cancelled = false",
        "grain_default": "daily",
        "numerator_source": "orders",
        "denominator_source": "orders",
        "owner_team": "Finance",
        "owner_contact": "finance-analytics@demo.com",
        "freshness_sla_minutes": 30,
        "material_threshold_pct": 0.05,
        "statistical_threshold_sigma": 2.5,
        "drivers": [
            {"dimension": "product_category", "weight": 0.50},
            {"dimension": "channel", "weight": 0.30},
            {"dimension": "region", "weight": 0.20},
        ],
        "access_roles": {
            "executive": None,
            "analyst": None,
            "regional_manager": "region = :user_region",
        },
    },
    {
        "kpi_id": "gross_margin",
        "display_name": "Gross Margin %",
        "description": "Percentage of revenue remaining after cost of goods sold",
        "formula_sql": "SUM(gross_margin) / NULLIF(SUM(revenue), 0) FROM orders WHERE is_cancelled = false",
        "grain_default": "daily",
        "numerator_source": "orders",
        "denominator_source": "orders",
        "owner_team": "Finance",
        "owner_contact": "finance-analytics@demo.com",
        "freshness_sla_minutes": 60,
        "material_threshold_pct": 0.03,
        "statistical_threshold_sigma": 2.5,
        "drivers": [
            {"dimension": "product_category", "weight": 0.55},
            {"dimension": "channel", "weight": 0.25},
            {"dimension": "region", "weight": 0.20},
        ],
        "access_roles": {
            "executive": None,
            "analyst": None,
            "regional_manager": "region = :user_region",
        },
    },
]


async def seed_kpi_definitions(db: AsyncSession):
    for kpi in KPI_DEFINITIONS:
        existing = await db.execute(
            select(KPIDefinition).where(KPIDefinition.kpi_id == kpi["kpi_id"])
        )
        if existing.scalar_one_or_none():
            continue
        entry = KPIDefinition(
            **kpi,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(entry)
    await db.commit()
    print(f"  Seeded {len(KPI_DEFINITIONS)} KPI definitions")
