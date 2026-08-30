# FINSE AI - 3-Minute Demo Script

## Opening (30 seconds)

FINSE AI is a KPI intelligence platform that takes raw e-commerce data from multiple sources, monitors five core business metrics in real time, detects anomalies, automatically diagnoses what caused each movement using five analytical methods, and generates confidence-gated natural language explanations tailored to different user roles. Instead of dashboards that tell you what happened, this platform tells you why it happened and what to do about it.

## The Data Layer (30 seconds)

The platform ingests data from three sources with different grains and refresh cadences:
- Orders table with transactional-level data, refreshing every 30 minutes
- Web analytics with session-level data, refreshing hourly
- Marketing spend with daily campaign-level data

From these, five connected KPIs are computed: Revenue, Order Count, Conversion Rate, Average Order Value, and Gross Margin. Each KPI has a governance contract that defines exactly how it is calculated, what SQL formula produces it, which driver dimensions can explain movements, what the material change threshold is, the freshness SLA, and which roles can access it. You can see all of this on the Governance page.

## Anomaly Detection and Root Cause Analysis (40 seconds)

When a KPI breaches its material threshold, the system creates an incident and runs five analytical methods:
- Contribution decomposition breaks down the change by dimension
- Segmentation analysis identifies which segments drove the shift
- Linear regression finds statistically significant features
- Gradient boosting captures non-linear relationships
- SHAP values provide feature-level explainability

These methods run independently, and the system merges their results to produce a ranked list of drivers with contribution percentages. For example, in Scenario 1, a revenue drop is automatically attributed to four factors: mobile conversion decline at 38%, top-SKU stockouts at 28%, paid search budget cuts at 22%, and product mix shift at 12%.

## Confidence Gating and Abstention (30 seconds)

Not every analysis is reliable. The system computes a confidence score from five components: data freshness, method agreement, statistical significance, sample size, and data coverage. If the score falls below threshold, the system refuses to generate a narrative and instead shows an abstention notice explaining why. Scenario 2 demonstrates this, where data sources are stale, null rates are high, and analytical methods disagree, so the system withholds its explanation rather than producing a misleading one. Scenario 3 shows a newly launched product with only 8 days of data, where confidence is low because there is insufficient history for reliable trend analysis.

## Role-Based Personas (20 seconds)

Four user roles see different things:
- The CEO gets plain English summaries with dollar impact, no jargon
- The Analyst gets statistical detail with R-squared values, SHAP explanations, and suggested follow-up analyses
- Regional Managers see only their region's data, with suggestions they can act on locally
- If a Regional Manager tries to access another region's data, the request is blocked and logged in the audit trail. Scenario 4 demonstrates this.

## Natural Language Q&A (20 seconds)

The Ask FINSE page lets any user type a question like "Why did revenue drop this week?" in plain English. The system classifies the intent, routes it to the right database query, retrieves actual analytical data, and passes it to the LLM to generate a structured answer with a headline, explanation, key drivers, and confidence caveats. The LLM only generates text from real data, it never makes up facts.

## Telemetry and Observability (10 seconds)

Every LLM call is logged with model name, token counts, latency, and estimated cost. The Telemetry page shows total spend, average latency, and a full audit trail of every system action. There is a clear separation between what the LLM does, which is generating text, and what deterministic code does, which is all the analytics, anomaly detection, and confidence scoring.
