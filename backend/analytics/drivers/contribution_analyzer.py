"""Additive decomposition — contribution of each dimension to the total delta."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text


@dataclass
class DriverContribution:
    dimension: str
    value: str
    current_total: float
    prior_total: float
    contribution_abs: float
    contribution_pct: float


async def analyze(db: AsyncSession, kpi_id: str, dimensions: list[str],
                  start: datetime, end: datetime) -> list[DriverContribution]:
    """Run additive decomposition across all candidate dimensions."""
    prior_start = start - (end - start)
    results = []

    table = "orders" if kpi_id in ("revenue", "orders", "aov", "gross_margin") else "web_analytics"
    value_expr = {
        "revenue": "SUM(revenue)",
        "orders": "COUNT(DISTINCT order_id)",
        "aov": "SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0)",
        "gross_margin": "SUM(gross_margin) / NULLIF(SUM(revenue), 0)",
        "conversion_rate": "SUM(conversions)::float / NULLIF(SUM(sessions), 0)",
    }.get(kpi_id, "SUM(revenue)")

    date_col = "order_date" if table == "orders" else "event_date"
    date_cast = "" if table == "orders" else "::date"

    for dim in dimensions:
        if dim in ("marketing_spend", "inventory_fill_rate"):
            continue  # handled by regression, not additive decomp

        sql = f"""
            SELECT {dim},
                   {value_expr} as metric_val
            FROM {table}
            WHERE {date_col} BETWEEN :start AND :end
              AND is_cancelled = false
            GROUP BY {dim}
        """ if table == "orders" else f"""
            SELECT {dim},
                   {value_expr} as metric_val
            FROM {table}
            WHERE {date_col} BETWEEN :start{date_cast} AND :end{date_cast}
            GROUP BY {dim}
        """

        try:
            current_rows = await db.execute(text(sql), {"start": start, "end": end})
            current_data = {str(r[0]): float(r[1] or 0) for r in current_rows}

            prior_rows = await db.execute(text(sql), {"start": prior_start, "end": start})
            prior_data = {str(r[0]): float(r[1] or 0) for r in prior_rows}
        except Exception:
            continue

        all_values = set(current_data.keys()) | set(prior_data.keys())
        total_current = sum(current_data.values())
        total_prior = sum(prior_data.values())
        total_delta = total_current - total_prior

        for val in all_values:
            curr = current_data.get(val, 0)
            prev = prior_data.get(val, 0)
            delta = curr - prev
            pct = delta / total_delta if total_delta != 0 else 0

            results.append(DriverContribution(
                dimension=dim,
                value=val,
                current_total=round(curr, 4),
                prior_total=round(prev, 4),
                contribution_abs=round(delta, 2),
                contribution_pct=round(pct, 4),
            ))

    results.sort(key=lambda x: abs(x.contribution_pct), reverse=True)
    return results
