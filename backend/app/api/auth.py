import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_tenant, get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.doctor_profile import DoctorProfile
from app.models.user import User
from app.schemas.auth import (
    AdminLoginRequest,
    BindDoctorRequest,
    LoginRequest,
    LoginResponse,
    UpdateProfileRequest,
    UserProfile,
)
from app.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


async def _build_user_profile(db: AsyncSession, user: User) -> UserProfile:
    """Build UserProfile with is_doctor flag from doctor_profiles table."""
    profile = UserProfile.model_validate(user)
    if user.role != "admin":
        stmt = select(DoctorProfile).where(
            DoctorProfile.user_id == user.id,
            DoctorProfile.is_active == True,
        )
        doctor = (await db.execute(stmt)).scalar_one_or_none()
        if doctor is not None:
            profile.is_doctor = True
            profile.doctor_nickname = doctor.nickname
            profile.doctor_avatar_url = doctor.avatar_url
    return profile


@router.post("/bind-doctor", response_model=LoginResponse)
async def bind_doctor(
    body: BindDoctorRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    token, user = await auth_service.bind_doctor(db, current_user, body.phone, body.name)
    return LoginResponse(
        token=token,
        user=await _build_user_profile(db, user),
    )


@router.post("/login", response_model=LoginResponse)
async def login(
    body: LoginRequest,
    tenant: str = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    token, user = await auth_service.login(db, body.code, tenant)
    return LoginResponse(
        token=token,
        user=await _build_user_profile(db, user),
    )


@router.post("/admin-login", response_model=LoginResponse)
async def admin_login(
    body: AdminLoginRequest,
    tenant: str = Depends(get_current_tenant),
    db: AsyncSession = Depends(get_db),
):
    token, user = await auth_service.admin_login(db, body.username, body.password, tenant)
    return LoginResponse(
        token=token,
        user=await _build_user_profile(db, user),
    )


@router.get("/profile", response_model=UserProfile)
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await _build_user_profile(db, current_user)


@router.put("/profile", response_model=UserProfile)
async def update_profile(
    body: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if body.nickname is not None:
        current_user.nickname = body.nickname
    if body.avatar_url is not None:
        current_user.avatar_url = body.avatar_url
    await db.commit()
    await db.refresh(current_user)
    return await _build_user_profile(db, current_user)


@router.post("/avatar", response_model=dict)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过5MB")
    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = f"avatar_{current_user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    avatar_dir = os.path.join(settings.UPLOAD_DIR, "avatars")
    os.makedirs(avatar_dir, exist_ok=True)
    filepath = os.path.join(avatar_dir, filename)
    with open(filepath, "wb") as f:
        f.write(content)
    avatar_url = f"/uploads/avatars/{filename}"
    current_user.avatar_url = avatar_url
    await db.commit()
    await db.refresh(current_user)
    return {"avatar_url": avatar_url}
