"""GradientBoosting feature importance ranker."""
from dataclasses import dataclass
import pandas as pd
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from datetime import datetime, timedelta


@dataclass
class FeatureImportance:
    feature: str
    importance: float
    rank: int


@dataclass
class MLRankerResult:
    importances: list[FeatureImportance]
    model_score: float  # R² on validation set
    model_type: str


async def analyze(db: AsyncSession, kpi_id: str,
                  end: datetime = None, lookback_days: int = 90) -> MLRankerResult:
    """Train GBM on daily features, return feature importances."""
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
               SUM(CASE WHEN is_new_customer THEN 1 ELSE 0 END)::float / COUNT(*) as new_cust_pct,
               EXTRACT(DOW FROM DATE(order_date)) as day_of_week
        FROM orders
        WHERE order_date BETWEEN :start AND :end AND is_cancelled = false
        GROUP BY DATE(order_date)
        ORDER BY dt
    """
    result = await db.execute(text(sql), {"start": start, "end": end})
    rows = result.fetchall()

    if len(rows) < 20:
        return MLRankerResult([], 0.0, "GradientBoosting")

    cols = ["dt", "daily_revenue", "daily_orders", "mobile_pct", "web_pct",
            "mobile_device_pct", "margin_pct", "avg_price", "avg_qty", "new_cust_pct", "day_of_week"]
    df = pd.DataFrame(rows, columns=cols).dropna()

    target = {
        "revenue": "daily_revenue", "orders": "daily_orders",
        "gross_margin": "margin_pct", "aov": "avg_price",
    }.get(kpi_id, "daily_revenue")

    features = [c for c in cols[2:] if c != target and c != "dt"]
    df = df.dropna(subset=features + [target])

    if len(df) < 20:
        return MLRankerResult([], 0.0, "GradientBoosting")

    try:
        from sklearn.ensemble import GradientBoostingRegressor
        from sklearn.model_selection import train_test_split

        X = df[features].astype(float).values
        y = df[target].astype(float).values

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        model = GradientBoostingRegressor(n_estimators=100, max_depth=3, random_state=42)
        model.fit(X_train, y_train)
        score = model.score(X_test, y_test)

        importances = sorted(
            zip(features, model.feature_importances_),
            key=lambda x: x[1], reverse=True,
        )

        return MLRankerResult(
            importances=[FeatureImportance(f, round(float(imp), 6), rank=i+1)
                         for i, (f, imp) in enumerate(importances)],
            model_score=round(max(score, 0.0), 4),
            model_type="GradientBoosting",
        )
    except Exception:
        return MLRankerResult([], 0.0, "GradientBoosting")
