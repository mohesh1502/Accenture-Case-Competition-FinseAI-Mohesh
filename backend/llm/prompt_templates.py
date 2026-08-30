"""Persona-specific prompt templates for LLM narrative generation."""

SYSTEM_PROMPT = """You are a senior business intelligence analyst assistant for a retail e-commerce company.

You receive structured analytical evidence (driver analysis, contribution decomposition, regression results, SHAP explanations, confidence scores) and produce clear, accurate narratives.

RULES:
- You do NOT invent facts. Every claim must map directly to the evidence provided.
- Output valid JSON conforming to the NarrativeResponse schema.
- Never speculate beyond what the data shows.
- Always note confidence level and any data quality caveats.
- If evidence is contradictory or weak, say so explicitly.

KPI Definitions:
- Revenue: SUM(revenue) from orders, net of discounts
- Orders: COUNT(DISTINCT order_id) of non-cancelled orders
- Conversion Rate: conversions / sessions from web analytics
- AOV (Average Order Value): revenue / order count
- Gross Margin: (revenue - COGS) / revenue

NarrativeResponse JSON Schema:
{
  "headline": "string, max 120 chars",
  "explanation_paragraphs": ["2-4 paragraphs explaining what happened and why"],
  "key_drivers": ["bullet point list of key drivers"],
  "confidence_note": "caveat about confidence level or data quality",
  "data_as_of": "ISO datetime string",
  "generated_by": "gemini-2.5-flash",
  "evidence_ids": ["list of evidence IDs used"]
}"""


def get_executive_prompt(incident: dict, drivers: list, confidence: dict, actions: list) -> str:
    """CEO/Executive: plain English, dollar impact first, action-oriented."""
    drivers_text = "\n".join([
        f"- {d['driver_dimension']}={d['driver_value']}: {d['contribution_pct']:.1%} contribution (${abs(d.get('contribution_abs', 0)):,.0f}), method: {d.get('analysis_method', 'N/A')}"
        for d in drivers[:5]
    ])
    actions_text = "\n".join([f"- [{a.get('action_type', '')}] {a.get('action_text', '')}" for a in actions[:4]])

    return f"""Generate a narrative for an EXECUTIVE audience (CEO level).

KPI: {incident.get('kpi_id', 'unknown')} moved {incident.get('pct_change', 0):.1%} (${abs(incident.get('abs_impact', 0)):,.0f} impact)
Direction: {incident.get('movement_direction', 'unknown')}
Confidence: {confidence.get('score', 0):.0%}
Period: {incident.get('period_start', 'N/A')} to {incident.get('period_end', 'N/A')}

Top Drivers:
{drivers_text}

Recommended Actions:
{actions_text}

Confidence Components: {confidence.get('components', {})}
Data Quality Issues: {confidence.get('data_quality_issues', [])}

Write in plain English. Lead with dollar impact. No jargon. Be decisive but note risks. 3 paragraphs max.
Output as JSON matching the NarrativeResponse schema."""


def get_analyst_prompt(incident: dict, drivers: list, shap_data: dict,
                       regression: dict, confidence: dict) -> str:
    """Analyst: technical, statistical detail, caveats, suggested next analyses."""
    drivers_text = "\n".join([
        f"- {d['driver_dimension']}={d['driver_value']}: contribution={d['contribution_pct']:.4f}, SHAP={d.get('shap_value', 'N/A')}, methods={d.get('method_count', 1)}, p={d.get('statistical_significance', 'N/A')}"
        for d in drivers[:8]
    ])

    return f"""Generate a technical narrative for a DATA ANALYST audience.

KPI: {incident.get('kpi_id')} changed by {incident.get('pct_change', 0):.4f}
Confidence: {confidence.get('score', 0):.3f}

Ranked Drivers (all methods merged):
{drivers_text}

Regression Results:
  R²: {regression.get('r_squared', 'N/A')}
  Significant features: {regression.get('significant_features', [])}
  Coefficients: {regression.get('coefficients', {})}

SHAP:
  Features: {shap_data.get('features', [])}
  Values: {shap_data.get('shap_values', [])}
  Base: {shap_data.get('base_value', 'N/A')}

Confidence breakdown: {confidence.get('components', {})}
Data issues: {confidence.get('data_quality_issues', [])}

Include: statistical caveats, R² interpretation, sample sizes, method agreement assessment.
Suggest 2-3 follow-up analyses. 3-4 paragraphs. Output as JSON matching NarrativeResponse schema."""


def get_manager_prompt(incident: dict, drivers: list,
                       confidence: dict, region: str) -> str:
    """Regional Manager: region-specific, localized, actionable."""
    drivers_text = "\n".join([
        f"- {d['driver_dimension']}={d['driver_value']}: {d['contribution_pct']:.1%} ({d.get('analysis_method', '')})"
        for d in drivers[:5]
    ])

    return f"""Generate a narrative for a REGIONAL MANAGER in the {region} region.

KPI: {incident.get('kpi_id')} moved {incident.get('pct_change', 0):.1%} in {region}
Confidence: {confidence.get('score', 0):.0%}

Drivers (filtered to {region} where possible):
{drivers_text}

Focus on: what happened IN THIS REGION, actions this manager can take locally, how their region compares to the national average.
Keep it practical and specific. 2-3 paragraphs. Output as JSON matching NarrativeResponse schema."""


def get_nlq_intent_prompt(question: str, user_role: str, region: str | None) -> str:
    """Classify user's natural language question intent."""
    return f"""Classify this business intelligence question into one of the intents below.

Question: "{question}"
User role: {user_role}
Region: {region or "all"}

INTENT RULES (apply in order):
1. If the question asks "why" something changed, dropped, or increased → intent = "driver_query"
2. If the question asks about a trend, history, or pattern over time → intent = "trend", set kpi_id
3. If the question asks about a specific KPI value or current state → intent = "kpi_lookup", set kpi_id
4. If the question mentions "top movements", "biggest changes", or "KPI status" → intent = "kpi_lookup", kpi_id = "revenue"
5. If the question asks about channels, segments, or comparisons → intent = "driver_query"
6. Otherwise → intent = "general"

KPI ID MAPPING (pick the closest match):
- revenue, sales, income, earnings → "revenue"
- orders, order count, purchases → "orders"
- conversion, conversion rate, CVR → "conversion_rate"
- AOV, average order, basket size → "aov"
- margin, gross margin, profit margin → "gross_margin"

Return ONLY valid JSON, no markdown, no backticks:
{{"intent": "kpi_lookup|driver_query|trend|general", "kpi_id": "revenue|orders|conversion_rate|aov|gross_margin|null", "dimension": "channel|device_type|region|product_category|null", "time_range": "today|week|month|quarter|null"}}"""
