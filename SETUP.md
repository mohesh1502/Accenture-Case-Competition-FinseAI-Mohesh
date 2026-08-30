# BusinessIntelligence.ai — Local Setup

## Prerequisites

- **Python 3.11+** with pip
- **Node.js 18+** with npm
- **PostgreSQL 15+** running locally
- **Google Gemini API key** (for LLM features)

## Quick Start

### 1. Create PostgreSQL database

```sql
CREATE DATABASE bi_platform;
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your database credentials and Google API key
```

### 3. Backend setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

### 4. Database migration & seed

```bash
# From backend/ directory with venv active
alembic upgrade head

# Seed with Olist data + demo users
cd ..
python -c "import asyncio; from data.seeds.master_seeder import run_master_seed; asyncio.run(run_master_seed())"
```

Or use the batch script: `setup_db.bat`

### 5. Start backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

Or use: `start_backend.bat`

### 6. Start frontend

```bash
cd frontend
npm install
npm run dev
```

Or use: `start_frontend.bat`

### 7. Open browser

Navigate to **http://localhost:5173** and select a demo persona.

## Demo Accounts

| Email | Role | Access |
|-------|------|--------|
| ceo@demo.com | Executive | Full dashboard, narratives, actions |
| analyst@demo.com | Analyst | Deep-dive, SQL evidence, SHAP |
| west@demo.com | Regional Manager | West region only |
| east@demo.com | Regional Manager | East region only |
| admin@demo.com | Admin | Governance, telemetry, audit |

Password for all: `demo123`

## Demo Scenarios

Use the **Scenario Selector** dropdown in the top bar:

1. **Multi-Factor Revenue Drop** — Revenue -18% from 4 simultaneous factors
2. **Low Confidence / Abstention** — Stale data triggers LLM gate block
3. **Sparse History** — New product with only 8 days of data
4. **Role-Based Security** — East anomaly invisible to West manager

## Architecture

```
Frontend (React/Vite :5173) → Backend (FastAPI :8000) → PostgreSQL
                                  ↓
                            Analytics Pipeline
                            (Pandas/sklearn/SHAP)
                                  ↓
                            Gemini API (LLM)
                            (gated by confidence)
```

Core principle: SQL, statistics, and ML establish quantitative truth first.
The LLM only converts verified evidence into persona-specific narratives.
