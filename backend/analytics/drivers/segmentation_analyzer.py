"""Segmentation analyzer — cut KPI by each dimension, compute per-segment delta."""
from dataclasses import dataclass
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text


@dataclass
class SegmentRow:
    dimension: str
    value: str
    current: float
    prior: float
    delta_abs: float
    delta_pct: float


async def analyze(db: AsyncSession, kpi_id: str, dimensions: list[str],
                  start: datetime, end: datetime) -> dict[str, list[SegmentRow]]:
    """For each dimension, compute per-segment current vs prior."""
    prior_start = start - (end - start)
    table = "orders" if kpi_id in ("revenue", "orders", "aov", "gross_margin") else "web_analytics"
    value_expr = {
        "revenue": "SUM(revenue)",
        "orders": "COUNT(DISTINCT order_id)",
        "conversion_rate": "SUM(conversions)::float / NULLIF(SUM(sessions), 0)",
        "aov": "SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0)",
        "gross_margin": "SUM(gross_margin) / NULLIF(SUM(revenue), 0)",
    }.get(kpi_id, "SUM(revenue)")

    date_col = "order_date" if table == "orders" else "event_date"
    result_map = {}

    for dim in dimensions:
        if dim in ("marketing_spend", "inventory_fill_rate"):
            continue

        sql = f"""
            SELECT {dim}, {value_expr} as val
            FROM {table}
            WHERE {date_col} BETWEEN :start AND :end
            GROUP BY {dim}
        """
        try:
            curr_rows = await db.execute(text(sql), {"start": start, "end": end})
            curr = {str(r[0]): float(r[1] or 0) for r in curr_rows}

            prior_rows = await db.execute(text(sql), {"start": prior_start, "end": start})
            prev = {str(r[0]): float(r[1] or 0) for r in prior_rows}
        except Exception:
            continue

        segments = []
        for val in set(curr.keys()) | set(prev.keys()):
            c = curr.get(val, 0)
            p = prev.get(val, 0)
            delta = c - p
            pct = delta / p if p != 0 else 0
            segments.append(SegmentRow(dim, val, round(c, 4), round(p, 4), round(delta, 2), round(pct, 4)))

        segments.sort(key=lambda s: abs(s.delta_pct), reverse=True)
        result_map[dim] = segments

    return result_map
