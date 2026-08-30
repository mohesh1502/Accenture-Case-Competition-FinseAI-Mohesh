"""Data Explorer — browse raw dataset tables."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.database import get_db

router = APIRouter(prefix="/admin/data-explorer", tags=["data-explorer"])

TABLES = {
    "orders": {
        "label": "Orders",
        "query": "SELECT * FROM orders",
        "count_query": "SELECT COUNT(*) FROM orders",
        "date_col": "order_date",
    },
    "web_analytics": {
        "label": "Web Analytics",
        "query": "SELECT * FROM web_analytics",
        "count_query": "SELECT COUNT(*) FROM web_analytics",
        "date_col": "event_date",
    },
    "inventory": {
        "label": "Inventory",
        "query": "SELECT * FROM inventory",
        "count_query": "SELECT COUNT(*) FROM inventory",
        "date_col": "snapshot_date",
    },
    "marketing_spend": {
        "label": "Marketing Spend",
        "query": "SELECT * FROM marketing_spend",
        "count_query": "SELECT COUNT(*) FROM marketing_spend",
        "date_col": "spend_date",
    },
}


@router.get("")
async def get_data_explorer(db: AsyncSession = Depends(get_db)):
    result = {}
    for key, cfg in TABLES.items():
        # Row count
        count_row = await db.execute(text(cfg["count_query"]))
        total_rows = count_row.scalar() or 0

        # Date range
        date_col = cfg["date_col"]
        date_range_row = await db.execute(
            text(f"SELECT MIN({date_col}), MAX({date_col}) FROM {key}")
        )
        date_range = date_range_row.fetchone()
        min_date = str(date_range[0]) if date_range and date_range[0] else None
        max_date = str(date_range[1]) if date_range and date_range[1] else None

        # Column names
        col_row = await db.execute(
            text(
                "SELECT column_name FROM information_schema.columns "
                f"WHERE table_name = '{key}' ORDER BY ordinal_position"
            )
        )
        columns = [r[0] for r in col_row.fetchall()]

        # Sample rows (20)
        sample_row = await db.execute(text(f"{cfg['query']} LIMIT 20"))
        rows = [dict(zip(columns, [_serialize(v) for v in r])) for r in sample_row.fetchall()]

        result[key] = {
            "label": cfg["label"],
            "total_rows": total_rows,
            "columns": columns,
            "date_range": {"min": min_date, "max": max_date},
            "sample": rows,
        }

    return result


def _serialize(v):
    """Convert non-JSON-serializable values to strings."""
    if v is None:
        return None
    if isinstance(v, (int, float, bool, str)):
        return v
    return str(v)
