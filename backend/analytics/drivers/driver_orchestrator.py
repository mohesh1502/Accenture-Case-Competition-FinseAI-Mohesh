"""
CRITICAL: Driver orchestrator — runs all 5 analysis methods, merges, ranks, writes DB.

This is the analytical core of the platform. It coordinates:
  1. contribution_analyzer — additive decomposition
  2. segmentation_analyzer — per-segment deltas
  3. regression_analyzer — OLS coefficients
  4. ml_ranker — GBM feature importances
  5. shap_explainer — SHAP values
Then merges results: drivers appearing in multiple methods get higher confidence.
"""
import uuid
from datetime import datetime, timedelta
from dataclasses import dataclass
from collections import defaultdict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.incidents import Incident
from app.models.drivers import Driver
from app.models.evidence import Evidence
from app.models.kpi_definitions import KPIDefinition

from analytics.drivers import contribution_analyzer, segmentation_analyzer
from analytics.drivers import regression_analyzer, ml_ranker, shap_explainer


@dataclass
class MergedDriver:
    dimension: str
    value: str
    contribution_pct: float
    contribution_abs: float
    methods: list[str]
    method_count: int
    confidence_contribution: float
    shap_value: float | None
    feature_importance_rank: int | None
    statistical_significance: float | None


@dataclass
class OrchestratorResult:
    drivers: list[MergedDriver]
    shap_result: object
    regression_result: object
    segment_data: dict
    evidence_count: int


async def orchestrate(db: AsyncSession, incident: Incident) -> OrchestratorResult:
    """Run all analytical methods, merge, rank, persist results."""
    # Load KPI definition
    kpi_def_result = await db.execute(
        select(KPIDefinition).where(KPIDefinition.kpi_id == incident.kpi_id)
    )
    kpi_def = kpi_def_result.scalar_one_or_none()
    if not kpi_def:
        return OrchestratorResult([], None, None, {}, 0)

    # Determine analysis window
    end = incident.period_end or incident.detected_at
    start = incident.period_start or (end - timedelta(days=3))

    # Get dimension list from KPI contract
    dimensions = [d["dimension"] for d in (kpi_def.drivers or [])]

    # ---- 1. Contribution Analysis ----
    contributions = await contribution_analyzer.analyze(db, incident.kpi_id, dimensions, start, end)

    # ---- 2. Segmentation Analysis ----
    segments = await segmentation_analyzer.analyze(db, incident.kpi_id, dimensions, start, end)

    # ---- 3. Regression Analysis ----
    regression = await regression_analyzer.analyze(db, incident.kpi_id, end=end)

    # ---- 4. ML Feature Importance ----
    ml_result = await ml_ranker.analyze(db, incident.kpi_id, end=end)

    # ---- 5. SHAP Explainer ----
    shap_result = await shap_explainer.analyze(db, incident.kpi_id, end=end)

    # ---- Merge Results ----
    driver_map: dict[str, dict] = defaultdict(lambda: {
        "dimension": "", "value": "", "contribution_pct": 0.0, "contribution_abs": 0.0,
        "methods": [], "shap_value": None, "rank": None, "significance": None,
    })

    # From contribution analysis
    for c in contributions[:10]:
        key = f"{c.dimension}:{c.value}"
        driver_map[key]["dimension"] = c.dimension
        driver_map[key]["value"] = c.value
        driver_map[key]["contribution_pct"] = c.contribution_pct
        driver_map[key]["contribution_abs"] = c.contribution_abs
        driver_map[key]["methods"].append("contribution")

    # From segmentation
    for dim, segs in segments.items():
        for s in segs[:5]:
            key = f"{s.dimension}:{s.value}"
            if key in driver_map:
                driver_map[key]["methods"].append("segmentation")
            else:
                driver_map[key]["dimension"] = s.dimension
                driver_map[key]["value"] = s.value
                driver_map[key]["contribution_pct"] = s.delta_pct
                driver_map[key]["contribution_abs"] = s.delta_abs
                driver_map[key]["methods"].append("segmentation")

    # From regression (significant features)
    for feat in regression.significant_features:
        # Map feature names to closest driver
        for key, d in driver_map.items():
            if feat.lower() in key.lower() or d["dimension"] in feat.lower():
                d["methods"].append("regression")
                d["significance"] = regression.p_values.get(feat, 0.05)
                break

    # From ML ranker
    for fi in ml_result.importances[:5]:
        for key, d in driver_map.items():
            if fi.feature.lower() in key.lower() or d["dimension"] in fi.feature.lower():
                d["methods"].append("ml_importance")
                d["rank"] = fi.rank
                break

    # From SHAP — map engineered feature names to driver dimensions/values
    shap_feature_map = {
        "mobile_pct": ("channel", "mobile"),
        "web_pct": ("channel", "web"),
        "mobile_device_pct": ("device_type", "mobile"),
        "margin_pct": ("gross_margin", None),
        "avg_price": ("aov", None),
        "avg_qty": ("quantity", None),
        "new_cust_pct": ("customer_type", "new"),
        "daily_orders": ("orders", None),
        "daily_revenue": ("revenue", None),
    }
    for feat, sv in zip(shap_result.features, shap_result.shap_values):
        mapped = shap_feature_map.get(feat)
        matched = False
        for key, d in driver_map.items():
            if mapped:
                dim, val = mapped
                if d["dimension"] == dim or (val and val in key.lower()):
                    d["methods"].append("shap")
                    d["shap_value"] = sv
                    matched = True
                    break
            if feat.lower() in key.lower() or d["dimension"] in feat.lower():
                d["methods"].append("shap")
                d["shap_value"] = sv
                matched = True
                break

    # Build merged driver list
    merged_drivers = []
    for key, d in driver_map.items():
        methods = list(set(d["methods"]))
        method_count = len(methods)
        confidence = min(0.95, 0.50 + 0.10 * method_count)

        merged_drivers.append(MergedDriver(
            dimension=d["dimension"],
            value=d["value"],
            contribution_pct=d["contribution_pct"],
            contribution_abs=d["contribution_abs"],
            methods=methods,
            method_count=method_count,
            confidence_contribution=round(confidence, 3),
            shap_value=d["shap_value"],
            feature_importance_rank=d["rank"],
            statistical_significance=d["significance"],
        ))

    # Sort: method_count DESC, then abs(contribution_pct) DESC
    merged_drivers.sort(key=lambda x: (-x.method_count, -abs(x.contribution_pct)))

    # ---- Persist to database ----
    evidence_count = 0
    for i, md in enumerate(merged_drivers[:10]):
        driver_row = Driver(
            id=uuid.uuid4(),
            incident_id=incident.id,
            driver_dimension=md.dimension,
            driver_value=md.value,
            contribution_pct=md.contribution_pct,
            contribution_abs=md.contribution_abs,
            analysis_method=md.methods[0] if md.methods else "contribution",
            statistical_significance=md.statistical_significance,
            confidence_contribution=md.confidence_contribution,
            shap_value=md.shap_value,
            feature_importance_rank=md.feature_importance_rank or (i + 1),
            method_count=md.method_count,
        )
        db.add(driver_row)

        # Write evidence for this driver
        evidence_row = Evidence(
            id=uuid.uuid4(),
            incident_id=incident.id,
            driver_id=driver_row.id,
            evidence_type="driver_analysis",
            title=f"Driver: {md.dimension} = {md.value} ({', '.join(md.methods)})",
            content_json={
                "dimension": md.dimension,
                "value": md.value,
                "contribution_pct": md.contribution_pct,
                "contribution_abs": md.contribution_abs,
                "methods": md.methods,
                "method_count": md.method_count,
                "shap_value": md.shap_value,
                "significance": md.statistical_significance,
            },
            method_label=", ".join(md.methods),
            source_tables=["orders", "web_analytics"],
            computed_at=datetime.utcnow(),
        )
        db.add(evidence_row)
        evidence_count += 1

    # Write overall evidence
    if regression.r_squared > 0:
        db.add(Evidence(
            id=uuid.uuid4(),
            incident_id=incident.id,
            evidence_type="regression",
            title="OLS Regression Results",
            content_json={
                "coefficients": regression.coefficients,
                "p_values": regression.p_values,
                "r_squared": regression.r_squared,
                "significant_features": regression.significant_features,
            },
            method_label="statsmodels OLS",
            source_tables=["orders"],
            computed_at=datetime.utcnow(),
        ))
        evidence_count += 1

    if shap_result.features:
        db.add(Evidence(
            id=uuid.uuid4(),
            incident_id=incident.id,
            evidence_type="shap",
            title="SHAP Feature Explanations",
            content_json={
                "features": shap_result.features,
                "shap_values": shap_result.shap_values,
                "base_value": shap_result.base_value,
            },
            method_label="SHAP TreeExplainer",
            source_tables=["orders"],
            computed_at=datetime.utcnow(),
        ))
        evidence_count += 1

    await db.commit()

    return OrchestratorResult(
        drivers=merged_drivers,
        shap_result=shap_result,
        regression_result=regression,
        segment_data=segments,
        evidence_count=evidence_count,
    )
