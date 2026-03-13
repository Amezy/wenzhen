from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_doctor
from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import UserProfile
from app.schemas.health_profile import HealthProfileResponse
from app.schemas.message import MessageListResponse, MessageResponse
from app.schemas.session import SessionListResponse, SessionResponse
from app.services import doctor_service

router = APIRouter(prefix="/api/doctor", tags=["doctor"])


class PatientListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[UserProfile]


class StatsResponse(BaseModel):
    patient_count: int
    session_count: int
    message_count: int


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    _doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    stats = await doctor_service.get_stats(db)
    return StatsResponse(**stats)


@router.get("/patients", response_model=PatientListResponse)
async def list_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=50),
    _doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    patients, total = await doctor_service.get_patients(db, page, page_size, search)
    return PatientListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[UserProfile.model_validate(p) for p in patients],
    )


@router.get("/patients/{user_id}/profile", response_model=HealthProfileResponse | None)
async def get_patient_profile(
    user_id: int,
    _doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    profile = await doctor_service.get_patient_profile(db, user_id)
    if profile is None:
        return None
    return HealthProfileResponse.model_validate(profile)


@router.get("/patients/{user_id}/sessions", response_model=SessionListResponse)
async def get_patient_sessions(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    sessions, total = await doctor_service.get_patient_sessions(db, user_id, page, page_size)
    return SessionListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[SessionResponse.model_validate(s) for s in sessions],
    )


@router.get(
    "/patients/{user_id}/sessions/{session_uid}/messages",
    response_model=MessageListResponse,
)
async def get_patient_messages(
    user_id: int,
    session_uid: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    messages, total = await doctor_service.get_patient_messages(
        db, user_id, session_uid, page, page_size
    )
    return MessageListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[MessageResponse.model_validate(m) for m in messages],
    )
