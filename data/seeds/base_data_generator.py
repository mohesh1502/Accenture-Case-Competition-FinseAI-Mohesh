"""
Load real Olist e-commerce data and map it to our schema.
Also synthesizes web_analytics, inventory, and marketing_spend
from the order patterns found in the data.
"""
import uuid
import random
import os
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, text

from app.models.orders import Order
from app.models.web_analytics import WebAnalytics
from app.models.inventory import Inventory
from app.models.marketing import MarketingSpend
from app.models.data_source_status import DataSourceStatus

random.seed(42)
np.random.seed(42)

REGIONS = ["North", "South", "East", "West", "Central"]
CHANNELS = ["web", "mobile", "app", "marketplace"]
DEVICE_TYPES = ["desktop", "mobile", "tablet"]
MARKETING_CHANNELS = ["paid_search", "social", "email", "affiliate", "display"]

# Map Brazilian states to our demo regions
STATE_TO_REGION = {
    "SP": "South", "RJ": "East", "MG": "East", "RS": "South",
    "PR": "South", "SC": "South", "BA": "Central", "PE": "North",
    "CE": "North", "GO": "Central", "DF": "Central", "ES": "East",
    "MT": "Central", "MS": "Central", "PA": "North", "MA": "North",
    "AM": "North", "RN": "North", "PB": "North", "AL": "North",
    "PI": "North", "SE": "North", "TO": "North", "RO": "West",
    "AC": "West", "RR": "West", "AP": "West",
}

MARGIN_BY_CATEGORY = {
    "health_beauty": 0.45, "computers_accessories": 0.28, "auto": 0.32,
    "bed_bath_table": 0.38, "furniture_decor": 0.40, "sports_leisure": 0.42,
    "garden_tools": 0.35, "toys": 0.50, "cool_stuff": 0.44,
    "housewares": 0.38, "watches_gifts": 0.55, "telephony": 0.22,
    "electronics": 0.20, "books_general_interest": 0.48, "fashion": 0.60,
    "pet_shop": 0.45, "office_furniture": 0.35, "musical_instruments": 0.40,
    "other": 0.35,
}


def load_olist_data(data_dir: str) -> pd.DataFrame:
    """Load and join Olist tables into a flat orders dataframe."""
    orders = pd.read_csv(os.path.join(data_dir, "olist_orders_dataset.csv"))
    items = pd.read_csv(os.path.join(data_dir, "olist_order_items_dataset.csv"))
    payments = pd.read_csv(os.path.join(data_dir, "olist_order_payments_dataset.csv"))
    products = pd.read_csv(os.path.join(data_dir, "olist_products_dataset.csv"))
    customers = pd.read_csv(os.path.join(data_dir, "olist_customers_dataset.csv"))
    categories = pd.read_csv(os.path.join(data_dir, "product_category_name_translation.csv"))

    # Aggregate items per order
    items_agg = items.groupby("order_id").agg(
        quantity=("order_item_id", "count"),
        total_price=("price", "sum"),
        freight=("freight_value", "sum"),
    ).reset_index()

    # Aggregate payments per order
    pay_agg = payments.groupby("order_id")["payment_value"].sum().reset_index()
    pay_agg.columns = ["order_id", "payment_value"]

    # Merge product category (take first item's category per order)
    first_item = items.groupby("order_id").first().reset_index()[["order_id", "product_id"]]
    first_item = first_item.merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
    first_item = first_item.merge(categories, on="product_category_name", how="left")
    first_item["category_en"] = first_item["product_category_name_english"].fillna("other")

    df = orders[orders["order_status"] == "delivered"].copy()
    df = df.merge(items_agg, on="order_id", how="inner")
    df = df.merge(pay_agg, on="order_id", how="left")
    df = df.merge(first_item[["order_id", "product_id", "category_en"]], on="order_id", how="left")
    df = df.merge(customers[["customer_id", "customer_state"]], on="customer_id", how="left")

    df["order_date"] = pd.to_datetime(df["order_purchase_timestamp"])
    df["region"] = df["customer_state"].map(STATE_TO_REGION).fillna("Central")
    df["category_en"] = df["category_en"].fillna("other")
    df["revenue"] = df["total_price"].fillna(0)
    df["margin_pct"] = df["category_en"].map(lambda c: MARGIN_BY_CATEGORY.get(c, 0.35))
    df["cogs"] = df["revenue"] * (1 - df["margin_pct"])
    df["gross_margin"] = df["revenue"] - df["cogs"]

    return df.dropna(subset=["order_date", "revenue"])


def assign_channel_device(df: pd.DataFrame) -> pd.DataFrame:
    """Assign channel and device_type based on realistic distributions."""
    n = len(df)
    channels = np.random.choice(
        CHANNELS,
        size=n,
        p=[0.35, 0.30, 0.20, 0.15],
    )
    devices = np.where(
        channels == "mobile", "mobile",
        np.where(
            channels == "app", np.random.choice(["mobile", "tablet"], size=n, p=[0.7, 0.3]),
            np.random.choice(DEVICE_TYPES, size=n, p=[0.55, 0.30, 0.15]),
        ),
    )
    df = df.copy()
    df["channel"] = channels
    df["device_type"] = devices
    return df


async def seed_base_data(db: AsyncSession, data_dir: str, batch_size: int = 2000):
    print("  Loading Olist data...")
    df = load_olist_data(data_dir)
    df = assign_channel_device(df)
    print(f"  Loaded {len(df)} delivered orders from Olist")

    # Clear existing base data (no scenario_tag = baseline)
    await db.execute(delete(Order).where(Order.scenario_tag == None))
    await db.commit()

    batch_id = uuid.uuid4()
    now = datetime.utcnow()
    orders = []

    for _, row in df.iterrows():
        is_new = random.random() < 0.25
        discount = round(float(row["revenue"]) * random.uniform(0, 0.05), 2)
        orders.append(Order(
            id=uuid.uuid4(),
            order_id=str(row["order_id"])[:50],
            order_date=row["order_date"].to_pydatetime(),
            region=str(row["region"]),
            channel=str(row["channel"]),
            device_type=str(row["device_type"]),
            product_id=str(row["product_id"])[:50] if pd.notna(row.get("product_id")) else "unknown",
            product_category=str(row["category_en"])[:100],
            quantity=int(row["quantity"]),
            unit_price=round(float(row["revenue"]) / max(int(row["quantity"]), 1), 2),
            cogs=round(float(row["cogs"]), 2),
            discount_amount=discount,
            revenue=round(float(row["revenue"]) - discount, 2),
            gross_margin=round(float(row["gross_margin"]) - discount, 2),
            customer_id=str(row["customer_id"])[:50],
            is_new_customer=is_new,
            is_cancelled=False,
            scenario_tag=None,
            ingested_at=now,
            source_batch_id=batch_id,
        ))

        if len(orders) >= batch_size:
            db.add_all(orders)
            await db.commit()
            orders = []

    if orders:
        db.add_all(orders)
        await db.commit()

    print(f"  Inserted {len(df)} orders")
    await _seed_web_analytics(db, df)
    await _seed_inventory(db, df)
    await _seed_marketing(db, df)
    await _update_data_source_status(db)


async def _seed_web_analytics(db: AsyncSession, df: pd.DataFrame):
    """Derive web analytics from order patterns."""
    await db.execute(delete(WebAnalytics).where(WebAnalytics.scenario_tag == None))
    await db.commit()

    # Group orders by date, region, channel, device to derive traffic
    df["date"] = df["order_date"].dt.date
    grouped = df.groupby(["date", "region", "channel", "device_type"]).agg(
        conversions=("order_id", "count"),
    ).reset_index()

    records = []
    batch_id = uuid.uuid4()
    now = datetime.utcnow()

    for _, row in grouped.iterrows():
        for hour in [9, 12, 15, 18, 20]:
            conv = max(1, int(row["conversions"]) // 5)
            sessions = int(conv / random.uniform(0.025, 0.065))
            cart = int(sessions * random.uniform(0.12, 0.22))
            checkout = int(cart * random.uniform(0.50, 0.75))
            records.append(WebAnalytics(
                id=uuid.uuid4(),
                event_date=row["date"],
                event_hour=hour,
                region=row["region"],
                channel=row["channel"],
                device_type=row["device_type"],
                sessions=sessions,
                page_views=int(sessions * random.uniform(2.5, 5.0)),
                add_to_cart_events=cart,
                checkout_starts=checkout,
                conversions=conv,
                conversion_rate=round(conv / max(sessions, 1), 6),
                bounce_rate=round(random.uniform(0.25, 0.55), 4),
                avg_session_duration_seconds=int(random.uniform(90, 480)),
                scenario_tag=None,
                ingested_at=now,
                source_batch_id=batch_id,
            ))

    db.add_all(records)
    await db.commit()
    print(f"  Inserted {len(records)} web_analytics rows")


async def _seed_inventory(db: AsyncSession, df: pd.DataFrame):
    """Create daily inventory snapshots from product/category distribution."""
    await db.execute(delete(Inventory).where(Inventory.scenario_tag == None))
    await db.commit()

    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()
    date_range = [min_date + timedelta(days=i) for i in range((max_date - min_date).days + 1)]

    # Get unique products
    products = df[["product_id", "category_en", "region"]].drop_duplicates(
        subset=["product_id", "region"]
    ).head(500)  # cap at 500 unique product×region combos

    records = []
    batch_id = uuid.uuid4()
    now = datetime.utcnow()

    for snap_date in date_range[::7]:  # weekly snapshots
        for _, p in products.iterrows():
            qty = random.randint(20, 500)
            reorder = random.randint(30, 100)
            is_stockout = qty == 0
            records.append(Inventory(
                id=uuid.uuid4(),
                snapshot_date=snap_date,
                product_id=str(p["product_id"])[:50],
                product_name=f"Product {str(p['product_id'])[:8]}",
                product_category=str(p["category_en"])[:100],
                region=str(p["region"]),
                warehouse_id=f"WH-{p['region'][:3].upper()}-01",
                quantity_on_hand=qty,
                quantity_reserved=random.randint(0, min(qty, 50)),
                reorder_point=reorder,
                is_stockout=is_stockout,
                days_of_supply=round(qty / max(random.randint(1, 10), 1), 1),
                scenario_tag=None,
                ingested_at=now,
                source_batch_id=batch_id,
            ))

        if len(records) >= 5000:
            db.add_all(records)
            await db.commit()
            records = []

    if records:
        db.add_all(records)
        await db.commit()
    print(f"  Inserted inventory snapshots")


async def _seed_marketing(db: AsyncSession, df: pd.DataFrame):
    """Synthesize daily marketing spend correlated with order volume."""
    await db.execute(delete(MarketingSpend).where(MarketingSpend.scenario_tag == None))
    await db.commit()

    daily = df.groupby("date").agg(
        daily_revenue=("revenue", "sum"),
        daily_orders=("order_id", "count"),
    ).reset_index()

    records = []
    batch_id = uuid.uuid4()
    now = datetime.utcnow()

    for _, day_row in daily.iterrows():
        base_rev = float(day_row["daily_revenue"])
        for channel in MARKETING_CHANNELS:
            for region in REGIONS:
                spend = round(base_rev * random.uniform(0.008, 0.025) / len(MARKETING_CHANNELS), 2)
                impressions = int(spend * random.uniform(200, 800))
                clicks = int(impressions * random.uniform(0.01, 0.05))
                attr_rev = round(spend * random.uniform(2.5, 6.0), 2)
                attr_orders = max(1, int(attr_rev / random.uniform(80, 200)))
                records.append(MarketingSpend(
                    id=uuid.uuid4(),
                    spend_date=day_row["date"],
                    channel=channel,
                    region=region,
                    campaign_id=f"CMP-{channel[:3].upper()}-{region[:2].upper()}",
                    impressions=impressions,
                    clicks=clicks,
                    spend_amount=spend,
                    attributed_revenue=attr_rev,
                    attributed_orders=attr_orders,
                    roas=round(attr_rev / max(spend, 0.01), 2),
                    scenario_tag=None,
                    ingested_at=now,
                    source_batch_id=batch_id,
                ))

        if len(records) >= 5000:
            db.add_all(records)
            await db.commit()
            records = []

    if records:
        db.add_all(records)
        await db.commit()
    print("  Inserted marketing_spend rows")


async def _update_data_source_status(db: AsyncSession):
    """Record fresh data source status after seeding."""
    now = datetime.utcnow()
    sources = [
        {"source_name": "orders", "sla_minutes": 30},
        {"source_name": "web_analytics", "sla_minutes": 60},
        {"source_name": "inventory", "sla_minutes": 1440},
        {"source_name": "marketing_spend", "sla_minutes": 1440},
    ]
    for s in sources:
        db.add(DataSourceStatus(
            id=uuid.uuid4(),
            source_name=s["source_name"],
            last_ingested_at=now,
            expected_next_at=now + timedelta(minutes=s["sla_minutes"]),
            sla_minutes=s["sla_minutes"],
            is_stale=False,
            staleness_minutes=0,
            record_count_last_batch=1000,
            null_rate_pct=0.001,
            duplicate_rate_pct=0.0,
            range_violation_count=0,
            scenario_tag=None,
            checked_at=now,
        ))
    await db.commit()
    print("  Updated data_source_status")
