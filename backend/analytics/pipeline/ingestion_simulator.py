"""Wrapper that reads from already-seeded PostgreSQL tables for batch stats."""
from datetime import datetime
from dataclasses import dataclass
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text


@dataclass
class BatchStats:
    table_name: str
    record_count: int
    latest_record_at: datetime | None
    null_rate_pct: float
    freshness_minutes: float | None


TABLE_CONFIG = {
    "orders": {
        "timestamp_col": "ingested_at",
        "check_cols": ["order_id", "revenue", "region", "channel"],
    },
    "web_analytics": {
        "timestamp_col": "ingested_at",
        "check_cols": ["sessions", "conversions", "region", "channel"],
    },
    "inventory": {
        "timestamp_col": "ingested_at",
        "check_cols": ["product_id", "quantity_on_hand", "region"],
    },
    "marketing_spend": {
        "timestamp_col": "ingested_at",
        "check_cols": ["channel", "spend_amount", "region"],
    },
}


async def get_latest_batch_stats(db: AsyncSession, table_name: str) -> BatchStats:
    """Returns count, freshness, null rates for a given table."""
    config = TABLE_CONFIG.get(table_name)
    if not config:
        return BatchStats(
            table_name=table_name,
            record_count=0,
            latest_record_at=None,
            null_rate_pct=0.0,
            freshness_minutes=None,
        )

    ts_col = config["timestamp_col"]
    check_cols = config["check_cols"]

    # Get record count and latest timestamp
    count_result = await db.execute(
        text(f"SELECT COUNT(*), MAX({ts_col}) FROM {table_name}")
    )
    row = count_result.fetchone()
    record_count = row[0] if row else 0
    latest_at = row[1] if row else None

    # Calculate freshness
    freshness_minutes = None
    if latest_at:
        delta = datetime.utcnow() - latest_at
        freshness_minutes = delta.total_seconds() / 60.0

    # Calculate null rate across key columns
    if record_count > 0:
        null_checks = " + ".join(
            [f"CASE WHEN {col} IS NULL THEN 1 ELSE 0 END" for col in check_cols]
        )
        null_result = await db.execute(
            text(
                f"SELECT SUM({null_checks})::float / (COUNT(*) * {len(check_cols)}) * 100 "
                f"FROM {table_name}"
            )
        )
        null_row = null_result.fetchone()
        null_rate_pct = float(null_row[0]) if null_row and null_row[0] else 0.0
    else:
        null_rate_pct = 0.0

    return BatchStats(
        table_name=table_name,
        record_count=record_count,
        latest_record_at=latest_at,
        null_rate_pct=round(null_rate_pct, 4),
        freshness_minutes=round(freshness_minutes, 2) if freshness_minutes else None,
    )
