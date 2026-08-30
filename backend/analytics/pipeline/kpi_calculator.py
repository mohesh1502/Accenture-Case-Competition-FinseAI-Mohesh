"""DuckDB-backed KPI computation with SQL evidence tracking."""
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.models.kpi_snapshots import KPISnapshot


@dataclass
class KPIResult:
    kpi_id: str
    value: float
    comparison_value: float | None
    pct_change: float | None
    abs_change: float | None
    grain: str
    sql_used: str
    computed_at: datetime = field(default_factory=datetime.utcnow)


async def calculate_revenue(db: AsyncSession, grain: str = "daily",
                            start: datetime = None, end: datetime = None,
                            region: str = None) -> KPIResult:
    if not end:
        end = datetime.utcnow()
    if not start:
        start = end - timedelta(days=1)
    prior_start = start - (end - start)
    prior_end = start

    where = "is_cancelled = false AND order_date BETWEEN :start AND :end"
    params = {"start": start, "end": end}
    if region:
        where += " AND region = :region"
        params["region"] = region

    sql = f"SELECT COALESCE(SUM(revenue), 0) FROM orders WHERE {where}"
    result = await db.execute(text(sql), params)
    current = float(result.scalar() or 0)

    prior_params = {**params, "start": prior_start, "end": prior_end}
    result2 = await db.execute(text(sql), prior_params)
    prior = float(result2.scalar() or 0)

    return _build_result("revenue", current, prior, grain, sql)


async def calculate_orders(db: AsyncSession, grain: str = "daily",
                           start: datetime = None, end: datetime = None,
                           region: str = None) -> KPIResult:
    if not end:
        end = datetime.utcnow()
    if not start:
        start = end - timedelta(days=1)
    prior_start = start - (end - start)

    where = "is_cancelled = false AND order_date BETWEEN :start AND :end"
    params = {"start": start, "end": end}
    if region:
        where += " AND region = :region"
        params["region"] = region

    sql = f"SELECT COUNT(DISTINCT order_id) FROM orders WHERE {where}"
    result = await db.execute(text(sql), params)
    current = float(result.scalar() or 0)

    prior_params = {**params, "start": prior_start, "end": start}
    result2 = await db.execute(text(sql), prior_params)
    prior = float(result2.scalar() or 0)

    return _build_result("orders", current, prior, grain, sql)


async def calculate_conversion_rate(db: AsyncSession, grain: str = "daily",
                                     start: datetime = None, end: datetime = None,
                                     region: str = None) -> KPIResult:
    if not end:
        end = datetime.utcnow()
    if not start:
        start = end - timedelta(days=1)
    prior_start = start - (end - start)

    where = "event_date BETWEEN :start AND :end"
    params = {"start": start.date(), "end": end.date()}
    if region:
        where += " AND region = :region"
        params["region"] = region

    sql = f"SELECT SUM(conversions)::float / NULLIF(SUM(sessions), 0) FROM web_analytics WHERE {where}"
    result = await db.execute(text(sql), params)
    current = float(result.scalar() or 0)

    prior_params = {**params, "start": prior_start.date(), "end": start.date()}
    result2 = await db.execute(text(sql), prior_params)
    prior = float(result2.scalar() or 0)

    return _build_result("conversion_rate", current, prior, grain, sql)


async def calculate_aov(db: AsyncSession, grain: str = "daily",
                        start: datetime = None, end: datetime = None,
                        region: str = None) -> KPIResult:
    if not end:
        end = datetime.utcnow()
    if not start:
        start = end - timedelta(days=1)
    prior_start = start - (end - start)

    where = "is_cancelled = false AND order_date BETWEEN :start AND :end"
    params = {"start": start, "end": end}
    if region:
        where += " AND region = :region"
        params["region"] = region

    sql = f"SELECT SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0) FROM orders WHERE {where}"
    result = await db.execute(text(sql), params)
    current = float(result.scalar() or 0)

    prior_params = {**params, "start": prior_start, "end": start}
    result2 = await db.execute(text(sql), prior_params)
    prior = float(result2.scalar() or 0)

    return _build_result("aov", current, prior, grain, sql)


async def calculate_gross_margin(db: AsyncSession, grain: str = "daily",
                                  start: datetime = None, end: datetime = None,
                                  region: str = None) -> KPIResult:
    if not end:
        end = datetime.utcnow()
    if not start:
        start = end - timedelta(days=1)
    prior_start = start - (end - start)

    where = "is_cancelled = false AND order_date BETWEEN :start AND :end"
    params = {"start": start, "end": end}
    if region:
        where += " AND region = :region"
        params["region"] = region

    sql = f"SELECT SUM(gross_margin) / NULLIF(SUM(revenue), 0) FROM orders WHERE {where}"
    result = await db.execute(text(sql), params)
    current = float(result.scalar() or 0)

    prior_params = {**params, "start": prior_start, "end": start}
    result2 = await db.execute(text(sql), prior_params)
    prior = float(result2.scalar() or 0)

    return _build_result("gross_margin", current, prior, grain, sql)


CALCULATORS = {
    "revenue": calculate_revenue,
    "orders": calculate_orders,
    "conversion_rate": calculate_conversion_rate,
    "aov": calculate_aov,
    "gross_margin": calculate_gross_margin,
}


async def run_all_kpis(db: AsyncSession, region: str = None) -> list[KPIResult]:
    """Run all 5 KPI calculations, store snapshots, return results."""
    results = []
    now = datetime.utcnow()
    for kpi_id, calc_fn in CALCULATORS.items():
        kpi_result = await calc_fn(db, region=region)
        results.append(kpi_result)

        db.add(KPISnapshot(
            id=uuid.uuid4(),
            kpi_id=kpi_id,
            snapshot_time=now,
            grain=kpi_result.grain,
            region=region,
            value=kpi_result.value,
            comparison_value=kpi_result.comparison_value,
            pct_change=kpi_result.pct_change,
            abs_change=kpi_result.abs_change,
            is_anomaly=abs(kpi_result.pct_change or 0) > 0.05,
            computed_by="sql",
        ))
    await db.commit()
    return results


def _build_result(kpi_id: str, current: float, prior: float, grain: str, sql: str) -> KPIResult:
    if prior and prior != 0:
        pct_change = (current - prior) / prior
        abs_change = current - prior
    else:
        pct_change = None
        abs_change = None
    return KPIResult(
        kpi_id=kpi_id,
        value=round(current, 4),
        comparison_value=round(prior, 4) if prior else None,
        pct_change=round(pct_change, 4) if pct_change is not None else None,
        abs_change=round(abs_change, 4) if abs_change is not None else None,
        grain=grain,
        sql_used=sql,
    )
