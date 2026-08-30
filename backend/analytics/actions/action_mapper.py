"""Static driver→lever→action mapping + DB persistence."""
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.action_recommendations import ActionRecommendation

DRIVER_LEVER_MAP = {
    ("device_type", "mobile"): {
        "lever": "mobile_ux_optimization",
        "actions": [
            {"text": "Audit mobile checkout funnel for friction points and broken payment flows", "type": "immediate", "owner": "product"},
            {"text": "A/B test streamlined mobile payment flow with fewer steps", "type": "short_term", "owner": "engineering"},
        ],
        "monitoring": ["mobile_conversion_rate", "mobile_checkout_abandonment"],
    },
    ("inventory", "stockout_top_skus"): {
        "lever": "inventory_replenishment",
        "actions": [
            {"text": "Issue emergency purchase orders for top stocked-out SKUs", "type": "immediate", "owner": "supply_chain"},
            {"text": "Review safety stock levels and reorder point calculations", "type": "short_term", "owner": "supply_chain"},
        ],
        "monitoring": ["stockout_rate", "revenue_per_sku"],
    },
    ("marketing_channel", "paid_search"): {
        "lever": "paid_search_budget_restore",
        "actions": [
            {"text": "Restore paid search budget to previous level and review campaign pause rationale", "type": "immediate", "owner": "marketing"},
            {"text": "Reallocate budget to highest-ROAS campaigns first", "type": "short_term", "owner": "marketing"},
        ],
        "monitoring": ["paid_search_roas", "attributed_revenue"],
    },
    ("product_category", "high_margin_mix"): {
        "lever": "product_mix_strategy",
        "actions": [
            {"text": "Review high-margin category promotions and bundle pricing", "type": "short_term", "owner": "merchandising"},
            {"text": "Analyze why high-margin product sales declined — pricing, availability, or demand shift", "type": "strategic", "owner": "merchandising"},
        ],
        "monitoring": ["gross_margin", "category_revenue_mix"],
    },
    ("channel", "mobile"): {
        "lever": "mobile_channel_optimization",
        "actions": [
            {"text": "Review mobile app crash reports and load times", "type": "immediate", "owner": "engineering"},
            {"text": "Compare mobile vs desktop funnel conversion at each step", "type": "short_term", "owner": "product"},
        ],
        "monitoring": ["mobile_conversion_rate", "mobile_revenue_share"],
    },
    ("region", "*"): {
        "lever": "regional_investigation",
        "actions": [
            {"text": "Investigate regional factors: local events, competitor actions, weather impacts", "type": "immediate", "owner": "regional_ops"},
        ],
        "monitoring": ["regional_revenue", "regional_orders"],
    },
}


async def get_actions(db: AsyncSession, drivers: list, incident_id) -> list[dict]:
    """Map drivers to actions and persist to database."""
    results = []
    for driver in drivers:
        key = (driver.dimension, driver.value)
        mapping = DRIVER_LEVER_MAP.get(key)

        if not mapping:
            # Try wildcard match
            mapping = DRIVER_LEVER_MAP.get((driver.dimension, "*"))
        if not mapping:
            continue

        for action in mapping["actions"]:
            rec = ActionRecommendation(
                id=uuid.uuid4(),
                incident_id=incident_id,
                lever=mapping["lever"],
                action_text=action["text"],
                action_type=action["type"],
                owner_role=action["owner"],
                priority_score=round(abs(driver.contribution_pct) * 0.9, 3),
                monitoring_kpis=mapping["monitoring"],
                generated_by="rule_engine",
                created_at=datetime.utcnow(),
            )
            db.add(rec)
            results.append({
                "lever": mapping["lever"],
                "action_text": action["text"],
                "action_type": action["type"],
                "owner_role": action["owner"],
                "monitoring_kpis": mapping["monitoring"],
                "generated_by": "rule_engine",
            })

    await db.commit()
    return results
