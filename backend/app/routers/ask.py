"""Ask FINSE AI — natural language query router."""
import traceback
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/ask", tags=["ask"])


class AskRequest(BaseModel):
    question: str


@router.post("")
async def ask(
    payload: AskRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
        from llm.nlq_router import route_question
        return await route_question(payload.question, current_user, db)
    except Exception as e:
        tb = traceback.format_exc()
        print(f"[ASK ERROR] {e}\n{tb}")
        return JSONResponse(
            status_code=500,
            content={
                "answer": f"Backend error: {str(e)[:300]}",
                "intent": "error",
                "routing": "none",
            },
        )


@router.get("/suggestions")
async def suggestions(current_user: User = Depends(get_current_user)):
    base = [
        "Why did revenue drop this week?",
        "Which channel has the lowest conversion rate?",
        "What are the top KPI movements today?",
        "Show me gross margin trend for the last 30 days",
    ]
    if current_user.role == "regional_manager":
        return [f"[{current_user.region}] {q}" for q in base]
    return base
