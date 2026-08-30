"""Cross-source agreement: do multiple sources agree on the direction of change?"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.kpi_snapshots import KPISnapshot


async def score(db: AsyncSession, kpi_id: str) -> float:
    result = await db.execute(
        select(KPISnapshot)
        .where(KPISnapshot.kpi_id.in_(["revenue", "orders", "conversion_rate"]))
        .order_by(desc(KPISnapshot.snapshot_time))
        .limit(15)
    )
    snapshots = result.scalars().all()

    if len(snapshots) < 2:
        return 0.5

    directions = []
    for s in snapshots:
        if s.pct_change is not None:
            directions.append("down" if float(s.pct_change) < 0 else "up")

    if not directions:
        return 0.5

    most_common = max(set(directions), key=directions.count)
    agreement_ratio = directions.count(most_common) / len(directions)
    return round(agreement_ratio, 4)
