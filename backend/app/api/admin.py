import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import select as sa_select
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin, require_super_admin
from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.models.doctor_profile import DoctorProfile
from app.models.user import User
from app.schemas.auth import UserProfile
from app.schemas.doctor_profile import (
    DoctorListResponse,
    DoctorProfileCreate,
    DoctorProfileResponse,
    DoctorProfileUpdate,
)
from app.schemas.health_profile import HealthProfileResponse
from app.schemas.message import MessageListResponse, MessageResponse
from app.schemas.session import SessionListResponse, SessionResponse
from app.services import admin_service

router = APIRouter(prefix="/api/admin", tags=["admin"])


class PatientListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[UserProfile]


class StatsResponse(BaseModel):
    patient_count: int
    doctor_count: int


# ── Existing endpoints (migrated from doctor.py) ──


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stats = await admin_service.get_stats(db)
    return StatsResponse(**stats)


@router.get("/patients", response_model=PatientListResponse)
async def list_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=50),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    patients, total = await admin_service.get_patients(db, page, page_size, search)
    return PatientListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[UserProfile.model_validate(p) for p in patients],
    )


@router.get("/patients/{user_id}/profile", response_model=HealthProfileResponse | None)
async def get_patient_profile(
    user_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    profile = await admin_service.get_patient_profile(db, user_id)
    if profile is None:
        return None
    return HealthProfileResponse.model_validate(profile)


@router.get("/patients/{user_id}/sessions", response_model=SessionListResponse)
async def get_patient_sessions(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    sessions, total = await admin_service.get_patient_sessions(db, user_id, page, page_size)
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
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    messages, total = await admin_service.get_patient_messages(
        db, user_id, session_uid, page, page_size
    )
    return MessageListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[MessageResponse.model_validate(m) for m in messages],
    )


# ── New doctor management endpoints ──


@router.get("/doctors", response_model=DoctorListResponse)
async def list_doctors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    items, total = await admin_service.get_doctors(db, page, page_size)
    return DoctorListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[DoctorProfileResponse(**item) for item in items],
    )


@router.post("/doctors", response_model=DoctorProfileResponse)
async def authorize_doctor(
    body: DoctorProfileCreate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await admin_service.authorize_doctor(db, body)
    return DoctorProfileResponse(**result)


@router.put("/doctors/{doctor_id}", response_model=DoctorProfileResponse)
async def update_doctor(
    doctor_id: int,
    body: DoctorProfileUpdate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await admin_service.update_doctor_profile(db, doctor_id, body)
    return DoctorProfileResponse(**result)


@router.delete("/doctors/{doctor_id}")
async def revoke_doctor(
    doctor_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await admin_service.revoke_doctor(db, doctor_id)
    return {"message": "医生授权已撤销"}


@router.post("/doctors/{doctor_id}/photo")
async def upload_doctor_photo(
    doctor_id: int,
    file: UploadFile = File(...),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过5MB")

    ext = "jpg"
    if file.content_type == "image/png":
        ext = "png"
    filename = f"doctor_{doctor_id}_{uuid.uuid4().hex[:8]}.{ext}"
    photo_dir = os.path.join(settings.UPLOAD_DIR, "doctors")
    os.makedirs(photo_dir, exist_ok=True)
    filepath = os.path.join(photo_dir, filename)
    with open(filepath, "wb") as f:
        f.write(content)

    avatar_url = f"/uploads/doctors/{filename}"

    stmt = sa_select(DoctorProfile).where(DoctorProfile.id == doctor_id)
    result = await db.execute(stmt)
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("医生不存在")

    user_stmt = sa_select(User).where(User.id == profile.user_id)
    user = (await db.execute(user_stmt)).scalar_one()
    user.avatar_url = avatar_url
    await db.commit()

    return {"avatar_url": avatar_url}


# ── Admin user management (super admin only) ──


class AdminCreateRequest(BaseModel):
    username: str
    password: str
    nickname: str | None = None


class AdminListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[UserProfile]


@router.get("/admins", response_model=AdminListResponse)
async def list_admins(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    admins, total = await admin_service.get_admins(db, page, page_size)
    return AdminListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[UserProfile.model_validate(a) for a in admins],
    )


@router.post("/admins", response_model=UserProfile)
async def create_admin(
    body: AdminCreateRequest,
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    admin = await admin_service.create_admin(db, body.username, body.password, body.nickname)
    return UserProfile.model_validate(admin)


@router.delete("/admins/{admin_id}")
async def delete_admin(
    admin_id: int,
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    await admin_service.delete_admin(db, admin_id)
    return {"message": "管理员已删除"}
