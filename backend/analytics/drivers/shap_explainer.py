"""SHAP TreeExplainer for model-level feature explanations."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from datetime import datetime, timedelta


@dataclass
class SHAPResult:
    features: list[str]
    shap_values: list[float]
    base_value: float


async def analyze(db: AsyncSession, kpi_id: str,
                  end: datetime = None, lookback_days: int = 90) -> SHAPResult:
    """Train GBM and compute SHAP values for the most recent period."""
    if not end:
        end = datetime.utcnow()
    start = end - timedelta(days=lookback_days)

    sql = """
        SELECT DATE(order_date) as dt,
               SUM(revenue) as daily_revenue,
               COUNT(DISTINCT order_id) as daily_orders,
               SUM(CASE WHEN channel='mobile' THEN 1 ELSE 0 END)::float / COUNT(*) as mobile_pct,
               SUM(CASE WHEN channel='web' THEN 1 ELSE 0 END)::float / COUNT(*) as web_pct,
               SUM(CASE WHEN device_type='mobile' THEN 1 ELSE 0 END)::float / COUNT(*) as mobile_device_pct,
               SUM(gross_margin) / NULLIF(SUM(revenue), 0) as margin_pct,
               AVG(unit_price) as avg_price,
               AVG(quantity) as avg_qty,
               SUM(CASE WHEN is_new_customer THEN 1 ELSE 0 END)::float / COUNT(*) as new_cust_pct
        FROM orders
        WHERE order_date BETWEEN :start AND :end AND is_cancelled = false
        GROUP BY DATE(order_date)
        ORDER BY dt
    """
    result = await db.execute(text(sql), {"start": start, "end": end})
    rows = result.fetchall()

    cols = ["dt", "daily_revenue", "daily_orders", "mobile_pct", "web_pct",
            "mobile_device_pct", "margin_pct", "avg_price", "avg_qty", "new_cust_pct"]

    if len(rows) < 20:
        return SHAPResult([], [], 0.0)

    df = pd.DataFrame(rows, columns=cols).dropna()
    target = {
        "revenue": "daily_revenue", "orders": "daily_orders",
        "gross_margin": "margin_pct", "aov": "avg_price",
    }.get(kpi_id, "daily_revenue")

    features = [c for c in cols[2:] if c != target and c != "dt"]
    df = df.dropna(subset=features + [target])

    if len(df) < 20:
        return SHAPResult([], [], 0.0)

    try:
        from sklearn.ensemble import GradientBoostingRegressor
        import shap

        X = df[features].astype(float)
        y = df[target].astype(float)

        model = GradientBoostingRegressor(n_estimators=100, max_depth=3, random_state=42)
        model.fit(X, y)

        explainer = shap.TreeExplainer(model)
        # Explain the last row (most recent period)
        last_row = X.iloc[[-1]]
        shap_vals = explainer.shap_values(last_row)

        if isinstance(shap_vals, np.ndarray):
            vals = shap_vals[0].tolist()
        else:
            vals = [0.0] * len(features)

        base_val = float(explainer.expected_value) if np.isscalar(explainer.expected_value) else float(explainer.expected_value[0])

        return SHAPResult(
            features=features,
            shap_values=[round(v, 6) for v in vals],
            base_value=round(base_val, 4),
        )
    except Exception:
        return SHAPResult([], [], 0.0)
