"""Sample size scorer — penalizes sparse history for new products/KPIs."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text


async def score(db: AsyncSession, kpi_id: str, product_id: str = None) -> tuple[float, bool]:
    """Returns (score, uses_peer_benchmark)."""
    if product_id:
        result = await db.execute(text(
            "SELECT COUNT(DISTINCT DATE(order_date)) FROM orders "
            "WHERE product_id = :pid AND is_cancelled = false"
        ), {"pid": product_id})
        days = result.scalar() or 0
    else:
        result = await db.execute(text(
            "SELECT COUNT(DISTINCT DATE(order_date)) FROM orders WHERE is_cancelled = false"
        ))
        days = result.scalar() or 0

    score_val = min(days / 30.0, 1.0)
    uses_peer = days < 14
    return round(score_val, 4), uses_peer
