"""Feedback router — submit, history, aggregate summary."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.feedback import Feedback
from pydantic import BaseModel
import uuid

router = APIRouter(prefix="/feedback", tags=["feedback"])


class FeedbackSubmit(BaseModel):
    incident_id: uuid.UUID
    feedback_type: str
    driver_id: uuid.UUID | None = None
    corrected_driver: str | None = None
    corrected_cause: str | None = None
    narrative_rating: int | None = None
    free_text: str | None = None


@router.post("")
async def submit_feedback(
    payload: FeedbackSubmit,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entry = Feedback(
        id=uuid.uuid4(),
        user_id=current_user.id,
        incident_id=payload.incident_id,
        driver_id=payload.driver_id,
        feedback_type=payload.feedback_type,
        corrected_driver=payload.corrected_driver,
        corrected_cause=payload.corrected_cause,
        narrative_rating=payload.narrative_rating,
        free_text=payload.free_text,
    )
    db.add(entry)
    await db.commit()
    return {"id": str(entry.id), "status": "submitted"}


@router.get("/history")
async def feedback_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Feedback)
        .where(Feedback.user_id == current_user.id)
        .order_by(desc(Feedback.created_at))
        .limit(50)
    )
    items = result.scalars().all()
    return [
        {
            "id": str(f.id),
            "incident_id": str(f.incident_id),
            "feedback_type": f.feedback_type,
            "narrative_rating": f.narrative_rating,
            "created_at": f.created_at.isoformat(),
        }
        for f in items
    ]
