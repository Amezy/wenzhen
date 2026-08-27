from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_doctor
from app.core.database import get_db
from app.models.user import User
from app.services import ai_assist_service

router = APIRouter(prefix="/api/ai-assist", tags=["ai-assist"])

_ALLOWED = {"medical_record", "diagnosis", "exam_interpret"}


class AIAssistRequest(BaseModel):
    kind: str          # medical_record | diagnosis | exam_interpret
    context: str = ""  # 医生已填信息拼接（主诉/现病史/检查所见等）


@router.post("/generate")
async def generate(
    body: AIAssistRequest,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    kind = body.kind if body.kind in _ALLOWED else "medical_record"
    return await ai_assist_service.generate(db, doctor.id, kind, body.context)
