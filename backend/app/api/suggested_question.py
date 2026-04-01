from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.suggested_question import SuggestedQuestionResponse
from app.services import suggested_question_service

router = APIRouter(prefix="/api/suggested-questions", tags=["suggested-questions"])


@router.get("", response_model=list[SuggestedQuestionResponse])
async def get_suggested_questions(
    count: int = Query(3, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
):
    questions = await suggested_question_service.get_random_active_questions(db, count)
    return [SuggestedQuestionResponse.model_validate(q) for q in questions]
