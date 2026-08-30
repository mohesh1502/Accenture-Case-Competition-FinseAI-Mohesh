"""Demo scenario control — activate, reset."""
import sys
import os

# Ensure project root (parent of backend/) is on path so 'data.seeds' is importable
_project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User, UserRole

router = APIRouter(prefix="/scenarios", tags=["scenarios"])

SCENARIOS = {
    "scenario_01": {
        "id": "scenario_01",
        "name": "Multi-Factor Revenue Drop",
        "description": "Revenue falls due to mobile conversion decline, stockouts, marketing reduction and product mix shift.",
    },
    "scenario_02": {
        "id": "scenario_02",
        "name": "Low Confidence / Abstention",
        "description": "Sources disagree or are stale; engine withholds root-cause attribution.",
    },
    "scenario_03": {
        "id": "scenario_03",
        "name": "Sparse History KPI",
        "description": "Newly launched product uses peer/category benchmarks with lower confidence.",
    },
    "scenario_04": {
        "id": "scenario_04",
        "name": "Role-Based Security",
        "description": "Regional Manager restricted to own region; unauthorized data blocked and audited.",
    },
}


@router.get("")
async def list_scenarios(current_user: User = Depends(get_current_user)):
    return list(SCENARIOS.values())


@router.post("/{scenario_id}/activate")
async def activate_scenario(
    scenario_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if scenario_id not in SCENARIOS:
        raise HTTPException(status_code=404, detail="Scenario not found")

    from data.seeds import master_seeder
    await master_seeder.activate_scenario(scenario_id, db)

    # Run the full analytics pipeline after seeding scenario data
    from app.routers.pipeline import run_pipeline
    pipeline_result = await run_pipeline(db)

    return {
        "status": "activated",
        "scenario": SCENARIOS[scenario_id],
        "pipeline": pipeline_result,
    }


@router.post("/reset")
async def reset_scenarios(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from data.seeds import master_seeder
    await master_seeder.reset_to_baseline(db)
    return {"status": "reset", "message": "Baseline data restored"}
