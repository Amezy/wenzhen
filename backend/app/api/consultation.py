from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.doctor_profile import DoctorListResponse, DoctorProfileResponse
from app.schemas.message import MessageListResponse, MessageResponse
from app.schemas.session import SessionListResponse, SessionResponse
from app.services import consultation_service

router = APIRouter(prefix="/api/consultation", tags=["consultation"])


class CreateSessionRequest(BaseModel):
    doctor_id: int


class SendMessageRequest(BaseModel):
    content: str


@router.get("/doctors", response_model=DoctorListResponse)
async def browse_doctors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=50),
    _user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await consultation_service.get_doctor_list(db, page, page_size, search)
    return DoctorListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[DoctorProfileResponse(**item) for item in items],
    )


@router.get("/doctors/{doctor_id}", response_model=DoctorProfileResponse)
async def get_doctor_detail(
    doctor_id: int,
    _user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await consultation_service.get_doctor_detail(db, doctor_id)
    return DoctorProfileResponse(**result)


@router.post("/sessions", response_model=SessionResponse)
async def create_session(
    body: CreateSessionRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    session = await consultation_service.create_or_get_session(db, user.id, body.doctor_id)
    return SessionResponse.model_validate(session)


@router.get("/sessions", response_model=SessionListResponse)
async def list_my_consultations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    sessions, total = await consultation_service.get_patient_consultations(
        db, user.id, page, page_size
    )
    return SessionListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[SessionResponse.model_validate(s) for s in sessions],
    )


@router.get(
    "/sessions/{session_uid}/messages",
    response_model=MessageListResponse,
)
async def get_messages(
    session_uid: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    messages, total = await consultation_service.get_messages(
        db, user.id, session_uid, page, page_size
    )
    return MessageListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[MessageResponse.model_validate(m) for m in messages],
    )


@router.post(
    "/sessions/{session_uid}/send",
    response_model=MessageResponse,
)
async def send_message(
    session_uid: str,
    body: SendMessageRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    message = await consultation_service.send_message(
        db, user.id, session_uid, body.content
    )
    return MessageResponse.model_validate(message)
