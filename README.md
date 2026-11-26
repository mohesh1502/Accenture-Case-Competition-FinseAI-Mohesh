# FINSE AI

**An evidence-first conversational business analyst for e-commerce.**

> A dashboard tells you what changed. An analyst should tell you why it may have changed — and when the evidence is not strong enough to say.

FINSE AI is a full-stack proof of concept that monitors business KPIs, investigates unusual changes using statistical and machine-learning methods, and translates the findings into natural-language explanations. Its defining design choice is to keep numerical analysis outside the language model and gate incident narratives on supporting evidence.

[Watch the project demonstration (11:23)](https://drive.google.com/file/d/1ghDV0KWxf-K4TKxhMR8kLcAKXUXDKTh6/view?usp=sharing) · [Explore the backend](backend/) · [Explore the frontend](frontend/)

Built by Mohesh V for the Accenture Case Competition 2026.

## What problem does it solve?

When revenue or conversion falls, dashboards expose the movement but often leave teams to investigate the underlying drivers manually. A standalone chatbot can produce a plausible explanation without sufficient evidence. FINSE AI combines analytical investigation with conversational access so a user can inspect the numbers behind an explanation, understand uncertainty and decide what to investigate next.

## What makes FINSE AI different?

| Capability | Implementation |
| --- | --- |
| KPI monitoring | Revenue, order count, conversion rate, average order value and gross margin, with governance contracts |
| Driver investigation | Contribution decomposition, segmentation, OLS regression, gradient boosting and SHAP |
| Evidence-first incident narratives | Explicit confidence, method-convergence and evidence checks before a narrative is generated |
| Natural-language questions | Ask FINSE classifies intent, retrieves analytical results and generates an answer using Gemini |
| Role-oriented experience | Executive summaries, analyst investigations, regional-manager views and administrative telemetry |
| Observability | Audit records, token counts, latency and estimated LLM cost |

## Architecture

```mermaid
flowchart TD
    A[React / TypeScript interface] --> B[FastAPI]
    B --> C[PostgreSQL / KPI contracts]
    C --> D[Anomaly detection and driver investigation]
    D --> E[Confidence scoring and evidence checks]
    E --> F{Incident narrative gate}
    F -->|Pass| G[Gemini: role-specific explanation]
    F -->|Fail| H[Abstention: insufficient evidence]
    B --> I[Ask FINSE: intent routing]
    I --> C
    I --> J[Gemini: answer from retrieved data]
    G --> K[Audit and telemetry]
    H --> K
    J --> K
```

The incident path and free-form Q&A path are separate in the current prototype. The incident gate is not yet uniformly enforced by the Q&A router.

### How confidence is calculated

The confidence aggregator uses the following weighted components:

| Component | Weight |
| --- | ---: |
| Data freshness | 30% |
| Data quality | 25% |
| Agreement | 20% |
| Sample size | 15% |
| Method consensus | 10% |

The [incident narrative guard](backend/llm/llm_guard.py) requires all three conditions:

1. A confidence score of at least 0.50.
2. At least one driver supported by two or more analytical methods.
3. Stored evidence for the incident.

If a condition fails, the guard blocks narrative generation and records the decision. The [confidence aggregator](backend/analytics/confidence/confidence_aggregator.py) also distinguishes low-confidence, caveated and higher-confidence outcomes. These scores are heuristic, not calibrated probabilities of correctness. Statistical association and feature importance do not establish causation.

## Explore the demo

The scenario selector provides four controlled scenarios. The baseline is based on the Olist e-commerce dataset; web analytics, inventory, marketing inputs and scenario perturbations are synthesized for demonstration.

| Scenario | What to inspect |
| --- | --- |
| Multi-factor revenue drop | Ranked drivers, statistical evidence, SHAP and recommended actions |
| Low confidence | Withheld incident narrative and data-quality warnings |
| Sparse history | Peer/category benchmarking when product history is insufficient |
| Regional access | Role-specific views and access-control behavior in the demo |

Try asking: **Why did revenue drop this week?** Compare the answer with the underlying driver and evidence views rather than treating the generated explanation as ground truth.

## Technology

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL
- **Analytics:** pandas, NumPy, SciPy, scikit-learn, statsmodels, SHAP
- **LLM:** Google Gemini API, prompt templates, structured responses and intent routing
- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Recharts, Zustand
- **Security and observability:** JWT authentication, role-aware views, audit logging, LLM latency and token telemetry

## Repository structure

```text
backend/
  app/          API routes, database models, authentication, telemetry
  analytics/    KPI calculation, anomaly detection, driver analysis, confidence
  llm/          Gemini integration, prompts, narrative guard, Q&A routing
  governance/   KPI contracts and lineage
  alembic/      Database migrations
frontend/       React and TypeScript application
contracts/      YAML KPI definitions
data/seeds/     Olist ingestion and controlled demo scenarios
```

Start with [confidence scoring](backend/analytics/confidence/confidence_aggregator.py), [the narrative guard](backend/llm/llm_guard.py), and [the natural-language query router](backend/llm/nlq_router.py).

## Run locally

This is a research/demo prototype, not a hosted production service. The recorded demonstration is the quickest way to evaluate it. The following setup notes reflect the current source, but a clean installation has not been independently tested.

### 1. Prerequisites

Python 3.11+, Node.js 18+, PostgreSQL 15+, a Gemini API key for language generation, and the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Clone using GitHub's **Code** button, then open the repository folder in your terminal.

### 2. Configure PostgreSQL and environment

Create a database named `businessintelligence`. Create a `.env` in the repository root (it is not shipped with the repo):

```dotenv
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5433/businessintelligence
SYNC_DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5433/businessintelligence
GOOGLE_API_KEY=YOUR_GEMINI_API_KEY
JWT_SECRET_KEY=YOUR_RANDOM_LOCAL_SECRET
```

Adjust host, port and credentials to match your installation. Also set `sqlalchemy.url` in `backend/alembic.ini` to your local synchronous PostgreSQL URL before migrating. Never commit actual credentials.

### 3. Configure dataset path

Extract the Olist CSV files. The current [master seeder](data/seeds/master_seeder.py) uses a machine-specific `DATA_DIR` constant; change it to the folder where you extracted the dataset. The loader expects the orders, order items, order payments, products, customers and category translation CSVs.

### 4. Install and initialize

From the repository root:

```bash
cd backend
python -m venv venv
```

Activate the environment (Windows PowerShell: `.\venv\Scripts\Activate.ps1`; macOS/Linux: `source venv/bin/activate`), then:

```bash
pip install -r requirements.txt
python -m alembic upgrade head
cd ..
python -m data.seeds.master_seeder
cd backend
python -m uvicorn main:app --reload --port 8001
```

The frontend's current Axios client targets port **8001**. If the configured Gemini model is unavailable for your account, select a supported Gemini model in `backend/llm/claude_client.py` (the filename is historical; the implementation uses Google Gemini).

In another terminal, from the repository root:

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). Backend health: [http://localhost:8001/health](http://localhost:8001/health). API documentation: [http://localhost:8001/docs](http://localhost:8001/docs).

### Demo personas

| Account | Role |
| --- | --- |
| ceo@demo.com | Executive |
| analyst@demo.com | Analyst |
| west.manager@demo.com | West regional manager |
| east.manager@demo.com | East regional manager |
| admin@demo.com | Administrator |

The seeded local demo accounts share the password `demo123`. These are intentionally non-production test credentials; do not expose the application publicly with these accounts.

## Current limitations and next experiments

- Confidence gating applies to incident narratives. Extend the same evidence checks and server-side regional authorization to all free-form Q&A routes.
- The application uses cloud Gemini for generation, not on-device inference.
- The prototype uses a historical dataset with synthesized complementary inputs and controlled scenarios; it is not connected to a live business.
- Telemetry is implemented, but no comparative latency, cost or accuracy benchmark is claimed.
- Improve installation reproducibility by removing machine-specific data paths, aligning environment and port configuration, and adding automated end-to-end tests.
- Compare a compact local model with the cloud model on evidence-grounded answers, abstention behavior, latency and resource consumption.

**The next question:** How much useful intelligence can we retain with less computation, without compromising trust in the result?

## Project context

FINSE AI was created as a case-competition proof of concept. It is an exploration of how data analysis, human judgement and generative AI can work together — not a claim of production readiness.
