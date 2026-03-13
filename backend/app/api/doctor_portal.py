from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_doctor
from app.core.database import get_db
from app.models.user import User
from app.schemas.message import MessageListResponse, MessageResponse
from app.schemas.session import SessionListResponse, SessionResponse
from app.services import doctor_portal_service

router = APIRouter(prefix="/api/doctor-portal", tags=["doctor-portal"])


class DoctorStatsResponse(BaseModel):
    consultation_count: int
    patient_count: int
    message_count: int


class ReplyRequest(BaseModel):
    content: str


@router.get("/stats", response_model=DoctorStatsResponse)
async def get_stats(
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    stats = await doctor_portal_service.get_doctor_stats(db, doctor.id)
    return DoctorStatsResponse(**stats)


@router.get("/consultations", response_model=SessionListResponse)
async def list_consultations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    sessions, total = await doctor_portal_service.get_consultations(
        db, doctor.id, page, page_size
    )
    return SessionListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[SessionResponse.model_validate(s) for s in sessions],
    )


@router.get(
    "/consultations/{session_uid}/messages",
    response_model=MessageListResponse,
)
async def get_messages(
    session_uid: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    messages, total = await doctor_portal_service.get_consultation_messages(
        db, doctor.id, session_uid, page, page_size
    )
    return MessageListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[MessageResponse.model_validate(m) for m in messages],
    )


@router.post(
    "/consultations/{session_uid}/reply",
    response_model=MessageResponse,
)
async def reply_to_consultation(
    session_uid: str,
    body: ReplyRequest,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    message = await doctor_portal_service.reply_to_consultation(
        db, doctor.id, session_uid, body.content
    )
    return MessageResponse.model_validate(message)
