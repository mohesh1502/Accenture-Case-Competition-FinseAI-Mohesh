"""OLS regression to identify significant KPI drivers."""
from dataclasses import dataclass
import pandas as pd
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from datetime import datetime, timedelta


@dataclass
class RegressionResult:
    coefficients: dict[str, float]
    p_values: dict[str, float]
    r_squared: float
    significant_features: list[str]


async def analyze(db: AsyncSession, kpi_id: str,
                  end: datetime = None, lookback_days: int = 90) -> RegressionResult:
    """Build daily feature matrix and run OLS regression."""
    if not end:
        end = datetime.utcnow()
    start = end - timedelta(days=lookback_days)

    # Build daily features from orders
    sql = """
        SELECT DATE(order_date) as dt,
               SUM(revenue) as daily_revenue,
               COUNT(DISTINCT order_id) as daily_orders,
               SUM(CASE WHEN channel='mobile' THEN revenue ELSE 0 END) / NULLIF(SUM(revenue), 0) as mobile_share,
               SUM(CASE WHEN channel='web' THEN revenue ELSE 0 END) / NULLIF(SUM(revenue), 0) as web_share,
               SUM(gross_margin) / NULLIF(SUM(revenue), 0) as margin_pct,
               AVG(unit_price) as avg_price,
               SUM(CASE WHEN is_new_customer THEN 1 ELSE 0 END)::float / NULLIF(COUNT(*), 0) as new_cust_pct
        FROM orders
        WHERE order_date BETWEEN :start AND :end
          AND is_cancelled = false
        GROUP BY DATE(order_date)
        ORDER BY dt
    """
    result = await db.execute(text(sql), {"start": start, "end": end})
    rows = result.fetchall()

    if len(rows) < 10:
        return RegressionResult({}, {}, 0.0, [])

    df = pd.DataFrame(rows, columns=["dt", "daily_revenue", "daily_orders",
                                      "mobile_share", "web_share", "margin_pct",
                                      "avg_price", "new_cust_pct"])

    target_col = {
        "revenue": "daily_revenue",
        "orders": "daily_orders",
        "gross_margin": "margin_pct",
        "aov": "avg_price",
    }.get(kpi_id, "daily_revenue")

    feature_cols = [c for c in ["mobile_share", "web_share", "margin_pct", "avg_price", "new_cust_pct"]
                    if c != target_col]

    df = df.dropna(subset=[target_col] + feature_cols)
    if len(df) < 10:
        return RegressionResult({}, {}, 0.0, [])

    try:
        import statsmodels.api as sm
        X = df[feature_cols].astype(float)
        X = sm.add_constant(X)
        y = df[target_col].astype(float)

        model = sm.OLS(y, X).fit(cov_type="HC1")

        coefficients = {k: round(float(v), 6) for k, v in model.params.items() if k != "const"}
        p_values = {k: round(float(v), 6) for k, v in model.pvalues.items() if k != "const"}
        significant = [k for k, p in p_values.items() if p < 0.05]

        return RegressionResult(
            coefficients=coefficients,
            p_values=p_values,
            r_squared=round(float(model.rsquared), 4),
            significant_features=significant,
        )
    except Exception:
        return RegressionResult({}, {}, 0.0, [])
