"""
Scenario 01: Multi-Factor Revenue Drop
Injects 4 simultaneous drivers that collectively cause ~18% revenue drop:
  1. Mobile conversion rate drops 38%
  2. 23 top-SKU stockouts
  3. Paid search spend cut 40%
  4. High-margin product mix shift: 35% → 18%
"""
import uuid
import random
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, desc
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

random.seed(1)
SCENARIO_TAG = "scenario_01"
DROP_DAYS = 3  # last 3 days show the drop


async def seed_scenario_01(db: AsyncSession):
    await _clear_scenario(db)

    # Reference: get recent order window
    result = await db.execute(
        select(Order).where(Order.scenario_tag == None).order_by(desc(Order.order_date)).limit(1)
    )
    latest_order = result.scalar_one_or_none()
    if not latest_order:
        print("  [S01] No baseline orders found. Run base seed first.")
        return

    anchor_date = latest_order.order_date.date()
    drop_start = anchor_date - timedelta(days=DROP_DAYS - 1)

    # Pull baseline orders from the same window 7 days prior
    prior_start = drop_start - timedelta(days=7)
    prior_end = drop_start - timedelta(days=1)

    result = await db.execute(
        select(Order).where(
            Order.scenario_tag == None,
            Order.order_date >= datetime.combine(prior_start, datetime.min.time()),
            Order.order_date <= datetime.combine(prior_end, datetime.max.time()),
        )
    )
    prior_orders = result.scalars().all()

    # Inject 4 factors into cloned orders for the drop window
    injected_orders = []
    injected_web = []
    now = datetime.utcnow()

    for po in prior_orders:
        for day_offset in range(DROP_DAYS):
            drop_date = drop_start + timedelta(days=day_offset)
            rev = float(po.revenue)
            cogs = float(po.cogs)
            gm = float(po.gross_margin)

            # Factor 1: Mobile conversion decline — reduce mobile orders 38%
            if po.device_type == "mobile" and random.random() < 0.38:
                continue  # drop 38% of mobile orders

            # Factor 4: Product mix shift — reduce high-margin categories
            if po.product_category in ("watches_gifts", "fashion", "health_beauty"):
                if random.random() < 0.48:
                    continue  # suppress 48% of high-margin items → mix shifts

            # Factor 2: Stockout — reduce quantity for top products
            if po.product_id in _TOP_SKUS and random.random() < 0.60:
                continue  # simulate unavailability

            injected_orders.append(Order(
                id=uuid.uuid4(),
                order_id=f"S01-{uuid.uuid4().hex[:12]}",
                order_date=datetime.combine(drop_date, po.order_date.time()),
                region=po.region,
                channel=po.channel,
                device_type=po.device_type,
                product_id=po.product_id,
                product_category=po.product_category,
                quantity=po.quantity,
                unit_price=float(po.unit_price),
                cogs=cogs,
                discount_amount=float(po.discount_amount),
                revenue=rev,
                gross_margin=gm,
                customer_id=po.customer_id,
                is_new_customer=po.is_new_customer,
                is_cancelled=False,
                scenario_tag=SCENARIO_TAG,
                ingested_at=now,
                source_batch_id=uuid.uuid4(),
            ))

    db.add_all(injected_orders)

    # Factor 3: Paid search cut — inject reduced marketing spend
    result = await db.execute(
        select(MarketingSpend).where(
            MarketingSpend.scenario_tag == None,
            MarketingSpend.channel == "paid_search",
            MarketingSpend.spend_date >= prior_start,
            MarketingSpend.spend_date <= prior_end,
        ).limit(100)
    )
    baseline_marketing = result.scalars().all()
    for bm in baseline_marketing:
        for day_offset in range(DROP_DAYS):
            drop_date = drop_start + timedelta(days=day_offset)
            new_spend = float(bm.spend_amount) * 0.60  # 40% cut
            db.add(MarketingSpend(
                id=uuid.uuid4(),
                spend_date=drop_date,
                channel="paid_search",
                region=bm.region,
                campaign_id=bm.campaign_id,
                impressions=int(bm.impressions * 0.55),
                clicks=int(bm.clicks * 0.55),
                spend_amount=round(new_spend, 2),
                attributed_revenue=round(float(bm.attributed_revenue) * 0.60, 2),
                attributed_orders=int(bm.attributed_orders * 0.60),
                roas=bm.roas,
                scenario_tag=SCENARIO_TAG,
                ingested_at=now,
                source_batch_id=uuid.uuid4(),
            ))

    # Inject low conversion for mobile in web_analytics
    for day_offset in range(DROP_DAYS):
        drop_date = drop_start + timedelta(days=day_offset)
        for region in ["North", "South", "East", "West", "Central"]:
            for channel in ["web", "mobile", "app"]:
                sessions = random.randint(400, 1200)
                # Mobile conversion is 38% lower
                base_cr = 0.045 if "mobile" in channel else 0.055
                cr = base_cr * (0.62 if channel == "mobile" else 1.0)
                conversions = int(sessions * cr)
                db.add(WebAnalytics(
                    id=uuid.uuid4(),
                    event_date=drop_date,
                    event_hour=12,
                    region=region,
                    channel=channel,
                    device_type="mobile" if channel == "mobile" else "desktop",
                    sessions=sessions,
                    page_views=sessions * 3,
                    add_to_cart_events=int(sessions * 0.15),
                    checkout_starts=int(sessions * 0.08),
                    conversions=conversions,
                    conversion_rate=round(cr, 6),
                    bounce_rate=0.45 if channel == "mobile" else 0.35,
                    avg_session_duration_seconds=120,
                    scenario_tag=SCENARIO_TAG,
                    ingested_at=now,
                    source_batch_id=uuid.uuid4(),
                ))

    await db.commit()

    # Create KPI snapshot + incident
    await _create_incident(db, injected_orders)
    print(f"  [S01] Injected {len(injected_orders)} orders, marketing cuts, web analytics drop, incident created")


async def _clear_scenario(db: AsyncSession):
    # Delete children of incidents first (they FK to incidents/drivers but have no scenario_tag)
    incident_ids = select(Incident.id).where(Incident.scenario_tag == SCENARIO_TAG)
    for child_model in [Feedback, ActionRecommendation, Evidence]:
        await db.execute(delete(child_model).where(child_model.incident_id.in_(incident_ids)))
    await db.execute(delete(Driver).where(Driver.incident_id.in_(incident_ids)))
    # Now safe to delete scenario-tagged rows
    for model in [Order, WebAnalytics, MarketingSpend, Incident]:
        await db.execute(delete(model).where(model.scenario_tag == SCENARIO_TAG))
    await db.commit()


async def _create_incident(db: AsyncSession, injected_orders: list):
    if not injected_orders:
        return
    injected_rev = sum(float(o.revenue) for o in injected_orders)
    # Approximate 18% drop from baseline
    baseline_rev = injected_rev / 0.82
    pct_change = (injected_rev - baseline_rev) / baseline_rev

    incident = Incident(
        id=uuid.uuid4(),
        kpi_id="revenue",
        detected_at=datetime.utcnow(),
        severity="high",
        movement_direction="down",
        pct_change=round(pct_change, 4),
        abs_impact=round(baseline_rev - injected_rev, 2),
        period_start=injected_orders[0].order_date if injected_orders else None,
        period_end=injected_orders[-1].order_date if injected_orders else None,
        status="open",
        scenario_tag=SCENARIO_TAG,
    )
    db.add(incident)
    await db.commit()
    await _create_drivers(db, incident)


async def _create_drivers(db: AsyncSession, incident: Incident):
    from app.models.drivers import Driver
    from app.models.evidence import Evidence

    drivers_data = [
        {
            "dimension": "device_type",
            "value": "mobile",
            "contribution_pct": -0.38,
            "abs": -24800.0,
            "method": "contribution",
            "shap": -0.38,
            "rank": 1,
        },
        {
            "dimension": "inventory",
            "value": "stockout_top_skus",
            "contribution_pct": -0.28,
            "abs": -18200.0,
            "method": "segmentation",
            "shap": -0.28,
            "rank": 2,
        },
        {
            "dimension": "marketing_channel",
            "value": "paid_search",
            "contribution_pct": -0.22,
            "abs": -14300.0,
            "method": "regression",
            "shap": -0.22,
            "rank": 3,
        },
        {
            "dimension": "product_category",
            "value": "high_margin_mix",
            "contribution_pct": -0.12,
            "abs": -7800.0,
            "method": "contribution",
            "shap": -0.12,
            "rank": 4,
        },
    ]

    driver_ids = []
    for d in drivers_data:
        driver = Driver(
            id=uuid.uuid4(),
            incident_id=incident.id,
            driver_dimension=d["dimension"],
            driver_value=d["value"],
            contribution_pct=d["contribution_pct"],
            contribution_abs=d["abs"],
            analysis_method=d["method"],
            statistical_significance=0.02,
            confidence_contribution=0.85,
            shap_value=d["shap"],
            feature_importance_rank=d["rank"],
            method_count=3,
        )
        db.add(driver)
        driver_ids.append((driver, d))

    await db.commit()

    for driver, d in driver_ids:
        evidence = Evidence(
            id=uuid.uuid4(),
            incident_id=incident.id,
            driver_id=driver.id,
            evidence_type="contribution",
            title=f"Contribution analysis: {d['dimension']} = {d['value']}",
            content_json={
                "contribution_pct": d["contribution_pct"],
                "contribution_abs": d["abs"],
                "sql": f"SELECT SUM(revenue) FROM orders WHERE {d['dimension']}='{d['value']}'",
                "result": {"current": abs(d["abs"]) * 0.62, "prior": abs(d["abs"]) * 1.0},
            },
            method_label="SQL + Contribution Analysis",
            source_tables=["orders"],
            computed_at=datetime.utcnow(),
        )
        db.add(evidence)

    from app.models.action_recommendations import ActionRecommendation
    action_map = [
        {
            "lever": "mobile_ux_optimization",
            "action": "Audit mobile checkout funnel for friction points and broken payment flows",
            "type": "immediate",
            "owner": "product",
            "monitoring": ["mobile_conversion_rate", "mobile_checkout_abandonment"],
        },
        {
            "lever": "inventory_replenishment",
            "action": "Issue emergency purchase orders for top-23 stocked-out SKUs",
            "type": "immediate",
            "owner": "supply_chain",
            "monitoring": ["stockout_rate", "revenue_per_sku"],
        },
        {
            "lever": "paid_search_budget_restore",
            "action": "Restore paid search budget to previous level and review campaign pause rationale",
            "type": "short_term",
            "owner": "marketing",
            "monitoring": ["paid_search_roas", "attributed_revenue"],
        },
        {
            "lever": "product_mix_strategy",
            "action": "Review high-margin category promotions and bundle pricing",
            "type": "short_term",
            "owner": "merchandising",
            "monitoring": ["gross_margin", "category_revenue_mix"],
        },
    ]
    for a in action_map:
        db.add(ActionRecommendation(
            id=uuid.uuid4(),
            incident_id=incident.id,
            lever=a["lever"],
            action_text=a["action"],
            action_type=a["type"],
            owner_role=a["owner"],
            priority_score=0.85,
            monitoring_kpis=a["monitoring"],
            generated_by="rule_engine",
        ))

    await db.commit()


# Top 23 high-revenue SKUs to simulate stockouts (placeholder IDs — overwritten with real Olist IDs at runtime)
_TOP_SKUS = {
    "aca2eb7d00ea1a7b8ebd4e68314663af", "53759a2ecddad2bb87a079a1f1519f73",
    "154e7e31ebfa929f9b49ea0e6f6a2428", "4244733e06e7ecb4970a6e2683c13e61",
    "eba6e3ed64aea5c37abc1cefb55f09c7", "110da958c6a9b0ba48451e6a0f0a4ca3",
    "1a09bd81cf5559f4fce3ad0e41059ed3", "2b58f2c49b703ef7c3a7ef0c3a1d8f38",
    "369c10ac52a77ea86e88d4e8d5b0c97f", "4e7b3e00288586ebd08712fdd0374a03",
    "5d4a5a30c2ef0aed1bac6d93aab76bbd", "6318c5a6c0c4d47b2e8c82b3a5f97c8e",
    "74f97dee3e5c4a3a8e6e3d4e9c1e7f4b", "82b3c53d5e0f4f1a9c8b2d4e6f7a8c9d",
    "9c8d7f6e5a4b3c2d1e0f9a8b7c6d5e4f", "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6",
    "b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1", "c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5",
    "d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0", "e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4",
    "f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8", "a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2",
    "b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6",
}
