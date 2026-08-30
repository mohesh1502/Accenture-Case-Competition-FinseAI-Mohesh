# FINSE AI

**KPI Intelligence Platform for E-Commerce**

FINSE AI monitors five core business KPIs in real time, detects anomalies, automatically diagnoses root causes using five independent analytical methods, and generates confidence-gated natural language explanations tailored to different user roles. Instead of dashboards that tell you *what* happened, this platform tells you *why* it happened and *what to do about it*.

---

## Features

### Real-Time KPI Monitoring
Five interconnected KPIs computed from transactional data: **Revenue**, **Order Count**, **Conversion Rate**, **Average Order Value**, and **Gross Margin**. Each KPI has a governance contract defining its SQL formula, driver dimensions, material change thresholds, freshness SLAs, and role-based access rules.

### Multi-Method Root Cause Analysis
When a KPI breaches its threshold, the system creates an incident and runs five analytical methods independently:
- **Contribution Decomposition** -- breaks down the change by dimension (channel, device, region)
- **Segmentation Analysis** -- identifies which segments drove the shift
- **Linear Regression (OLS)** -- finds statistically significant features with p-values
- **Gradient Boosting (GBM)** -- captures non-linear relationships via feature importance
- **SHAP TreeExplainer** -- provides model-level feature explanations

Results are merged: drivers identified by multiple methods receive higher confidence scores.

### Confidence Gating and Abstention
A five-component confidence score (data freshness, method agreement, statistical significance, sample size, data coverage) determines whether the system generates a narrative. If confidence falls below threshold, the system **refuses to explain** and instead shows an abstention notice describing why the analysis is unreliable.

### Role-Based Personas
| Role | User | What They See |
|------|------|---------------|
| CEO / Executive | ceo@demo.com | Plain English summaries with dollar impact, no jargon |
| Data Analyst | analyst@demo.com | Statistical detail, R-squared, SHAP charts, SQL evidence |
| Regional Manager (West) | west.manager@demo.com | West region data only, actionable local suggestions |
| Regional Manager (East) | east.manager@demo.com | East region data only, cross-region access blocked and audited |
| Admin | admin@demo.com | Full access, governance, telemetry, audit trail |

Password for all accounts: `demo123`

### Natural Language Q&A
The Ask FINSE page accepts plain English questions like *"Why did revenue drop this week?"* -- the system classifies intent, routes to the right data query, retrieves analytical results, and passes them to the LLM for a structured answer with headline, explanation, key drivers, and confidence caveats.

### Telemetry and Observability
Every LLM call is logged with model name, token counts, latency, and estimated cost. The audit trail tracks every system action including RBAC enforcement. Clear separation: the LLM generates text; deterministic code handles all analytics, anomaly detection, and confidence scoring.

---

## Demo Scenarios

Use the **Scenario Selector** dropdown in the top bar:

| # | Scenario | Description |
|---|----------|-------------|
| 1 | **Multi-Factor Revenue Drop** | Revenue -18% from four simultaneous factors: mobile conversion decline (38%), top-SKU stockouts (28%), paid search budget cuts (22%), and product mix shift (12%) |
| 2 | **Low Confidence -- Abstention** | Data sources are stale, null rates are high, and analytical methods disagree. System withholds its explanation rather than producing a misleading one |
| 3 | **Sparse History -- New Product** | Product launched 8 days ago with insufficient history for trend analysis. System flags low confidence and uses peer benchmarks instead |
| 4 | **Role-Based Security** | Severe anomaly injected in East region only. West manager sees normal KPIs. Cross-region access is blocked and logged in audit trail |

---

## Tech Stack

### Backend
- **FastAPI** -- async REST API
- **PostgreSQL** -- primary database (asyncpg driver)
- **SQLAlchemy 2.0** -- async ORM with Alembic migrations
- **Pandas / NumPy / SciPy** -- data processing
- **scikit-learn** -- GBM feature importance
- **statsmodels** -- OLS regression
- **SHAP** -- TreeExplainer for model explanations
- **Google Gemini** -- LLM for narrative generation and NLQ

### Frontend
- **React 18** with **TypeScript**
- **Vite** -- build tool
- **Tailwind CSS** -- styling (dark theme, Accenture-inspired design)
- **Recharts** -- charts (bar, pie, line, waterfall)
- **Zustand** -- state management
- **React Router** -- client-side routing
- **Axios** -- HTTP client

---

## Project Structure

```
.
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── app/
│   │   ├── config.py              # Environment settings
│   │   ├── database.py            # Async PostgreSQL connection
│   │   ├── models/                # SQLAlchemy models (14 tables)
│   │   ├── routers/               # API endpoints
│   │   ├── security/              # JWT auth, RBAC, row-level filtering, audit
│   │   └── middleware/            # Telemetry middleware
│   ├── analytics/
│   │   ├── detection/             # Anomaly detection (threshold + statistical)
│   │   ├── drivers/               # 5 analysis methods + orchestrator
│   │   ├── confidence/            # 5-component confidence scoring
│   │   ├── pipeline/              # KPI calculator, freshness checker
│   │   └── actions/               # Action recommendation mapper
│   ├── llm/                       # Gemini client, prompts, NLQ router, guards
│   ├── governance/                # KPI contracts, lineage tracker, semantic layer
│   └── alembic/                   # Database migrations
├── frontend/
│   └── src/
│       ├── pages/                 # 12 pages
│       ├── components/            # 25+ components across 8 modules
│       ├── store/                 # Zustand stores (auth, KPI, scenario, investigation, telemetry)
│       └── api/                   # Axios client with JWT interceptor
├── contracts/                     # YAML KPI governance contracts
├── data/seeds/                    # Data generators + 4 scenario scripts
├── DEMO_SCRIPT.md                 # 3-minute demo walkthrough
└── SETUP.md                       # Detailed setup instructions
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Google Gemini API key

### 1. Clone and configure

```bash
git clone https://github.com/mohesh1502/Accenture-Case-Competition-FinseAI-Mohesh.git
cd Accenture-Case-Competition-FinseAI-Mohesh

# Create .env in project root
cat > .env << EOF
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5433/businessintelligence
GOOGLE_API_KEY=your-gemini-api-key
JWT_SECRET_KEY=your-secret-key
EOF
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

### 3. Database setup

```sql
-- In psql:
CREATE DATABASE businessintelligence;
```

```bash
# Run migrations
alembic upgrade head

# Seed data (from project root)
cd ..
python -c "import asyncio; from data.seeds.master_seeder import run_master_seed; asyncio.run(run_master_seed())"
```

### 4. Start backend

```bash
cd backend
uvicorn main:app --reload --port 8001
```

### 5. Start frontend

```bash
cd frontend
npm install
npm run dev
```

### 6. Open browser

Navigate to **http://localhost:5173** and log in with any demo account.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/login` | JWT authentication |
| GET | `/kpis` | Current KPI values (role-filtered) |
| GET | `/kpis/incidents` | Active anomaly incidents |
| GET | `/kpis/{kpi_id}/history` | KPI time series |
| GET | `/investigation/{id}/drivers` | Ranked root cause drivers |
| GET | `/investigation/{id}/shap` | SHAP feature explanations |
| GET | `/investigation/{id}/evidence` | SQL evidence and lineage |
| POST | `/ask` | Natural language question |
| GET | `/governance/contracts` | KPI governance definitions |
| GET | `/data-explorer/tables` | Available data tables |
| POST | `/scenarios/{id}/activate` | Activate demo scenario |
| POST | `/scenarios/reset` | Reset to baseline |
| GET | `/telemetry/summary` | LLM cost and latency stats |
| GET | `/telemetry/audit` | Full audit trail |
| POST | `/feedback` | Submit user feedback |

---

## Architecture Diagram

```
                         ┌─────────────────────┐
                         │   React Frontend     │
                         │   (Vite + Tailwind)  │
                         └──────────┬───────────┘
                                    │ REST API
                         ┌──────────▼───────────┐
                         │   FastAPI Backend     │
                         │                       │
                         │  ┌─────────────────┐  │
                         │  │  JWT + RBAC +    │  │
                         │  │  Row-Level ACL   │  │
                         │  └────────┬────────┘  │
                         │           │           │
                    ┌────┼───────────┼───────────┼────┐
                    │    │  Analytics Pipeline   │    │
                    │    │                       │    │
                    │  ┌─▼──┐ ┌────┐ ┌────┐ ┌──▼─┐  │
                    │  │Cont│ │Seg │ │OLS │ │GBM │  │
                    │  │rib │ │ment│ │Reg │ │Rank│  │
                    │  └─┬──┘ └─┬──┘ └─┬──┘ └─┬──┘  │
                    │    │      │      │      │      │
                    │    └──┬───┴──┬───┴──┬───┘      │
                    │       │ SHAP │      │          │
                    │       └──┬───┘      │          │
                    │          │          │          │
                    │  ┌───────▼──────────▼───────┐  │
                    │  │  Driver Orchestrator     │  │
                    │  │  (merge + rank + score)  │  │
                    │  └───────────┬──────────────┘  │
                    │              │                  │
                    │  ┌───────────▼──────────────┐  │
                    │  │  Confidence Gate         │  │
                    │  │  (5-component scoring)   │  │
                    │  └───────────┬──────────────┘  │
                    └──────────────┼──────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  Google Gemini LLM          │
                    │  (narrative only if         │
                    │   confidence >= threshold)  │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  PostgreSQL                 │
                    │  (orders, web_analytics,    │
                    │   marketing, KPI snapshots, │
                    │   incidents, drivers,       │
                    │   evidence, audit_log)      │
                    └─────────────────────────────┘
```

**Core principle:** SQL, statistics, and ML establish quantitative truth first. The LLM only converts verified evidence into persona-specific narratives -- it never invents facts.

---

## License

This project was built for the Accenture Case Competition.
