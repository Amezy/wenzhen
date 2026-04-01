from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthError, NotFoundError
from app.core.security import hash_password
from app.models.doctor_profile import DoctorProfile
from app.models.health_profile import HealthProfile
from app.models.message import Message
from app.models.session import Session
from app.models.user import User
from app.schemas.doctor_profile import DoctorProfileCreate, DoctorProfileUpdate


# ── Existing functions (migrated from doctor_service) ──


async def get_patients(
    db: AsyncSession, page: int = 1, page_size: int = 20, search: str | None = None
) -> tuple[list[User], int]:
    base_filter = [User.role == "patient"]
    if search:
        keyword = f"%{search}%"
        base_filter.append(
            or_(User.nickname.ilike(keyword), User.phone.ilike(keyword))
        )

    count_stmt = (
        select(func.count())
        .select_from(User)
        .where(*base_filter)
    )
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    stmt = (
        select(User)
        .where(*base_filter)
        .order_by(User.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    patients = list(result.scalars().all())
    return patients, total


async def get_stats(db: AsyncSession) -> dict:
    patient_count = (await db.execute(
        select(func.count()).select_from(User).where(User.role == "patient")
    )).scalar()

    doctor_count = (await db.execute(
        select(func.count()).select_from(DoctorProfile).where(DoctorProfile.is_active == True)
    )).scalar()

    return {
        "patient_count": patient_count or 0,
        "doctor_count": doctor_count or 0,
    }


async def get_patient_profile(
    db: AsyncSession, user_id: int
) -> HealthProfile | None:
    await _ensure_patient_exists(db, user_id)
    stmt = select(HealthProfile).where(HealthProfile.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_patient_sessions(
    db: AsyncSession, user_id: int, page: int = 1, page_size: int = 20
) -> tuple[list[Session], int]:
    await _ensure_patient_exists(db, user_id)

    count_stmt = (
        select(func.count())
        .select_from(Session)
        .where(Session.user_id == user_id, Session.is_deleted == False)
    )
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    stmt = (
        select(Session)
        .where(Session.user_id == user_id, Session.is_deleted == False)
        .order_by(Session.last_message_at.is_(None), Session.last_message_at.desc(), Session.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    sessions = list(result.scalars().all())
    return sessions, total


async def get_patient_messages(
    db: AsyncSession, user_id: int, session_uid: str, page: int = 1, page_size: int = 20
) -> tuple[list[Message], int]:
    await _ensure_patient_exists(db, user_id)

    session_stmt = select(Session).where(
        Session.session_uid == session_uid,
        Session.user_id == user_id,
        Session.is_deleted == False,
    )
    session_result = await db.execute(session_stmt)
    session = session_result.scalar_one_or_none()
    if session is None:
        raise NotFoundError("会话不存在")

    count_stmt = (
        select(func.count())
        .select_from(Message)
        .where(Message.session_id == session.id)
    )
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    stmt = (
        select(Message)
        .where(Message.session_id == session.id)
        .order_by(Message.created_at.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    messages = list(result.scalars().all())
    return messages, total


# ── New doctor management functions ──


async def get_doctors(
    db: AsyncSession, page: int = 1, page_size: int = 20
) -> tuple[list[dict], int]:
    """List all doctors with their profiles (including inactive)."""
    count_stmt = (
        select(func.count())
        .select_from(DoctorProfile)
    )
    total = (await db.execute(count_stmt)).scalar() or 0

    stmt = (
        select(DoctorProfile, User)
        .outerjoin(User, DoctorProfile.user_id == User.id)
        .order_by(DoctorProfile.is_active.desc(), DoctorProfile.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    rows = result.all()

    items = []
    for profile, user in rows:
        items.append({
            "id": profile.id,
            "user_id": profile.user_id,
            "nickname": profile.nickname,
            "avatar_url": profile.avatar_url or (user.avatar_url if user else None),
            "phone": profile.phone,
            "gender": profile.gender,
            "birth_date": profile.birth_date,
            "id_card": profile.id_card,
            "is_bound": profile.user_id is not None,
            "title": profile.title,
            "specialty": profile.specialty,
            "hospital": profile.hospital,
            "department": profile.department,
            "introduction": profile.introduction,
            "is_active": profile.is_active,
            "created_at": profile.created_at,
        })

    return items, total


async def authorize_doctor(
    db: AsyncSession, data: DoctorProfileCreate
) -> dict:
    """Create a doctor profile with phone number (no user binding yet)."""
    # Check if phone already exists
    existing_stmt = select(DoctorProfile).where(DoctorProfile.phone == data.phone)
    existing = (await db.execute(existing_stmt)).scalar_one_or_none()

    if existing:
        # Reactivate if exists
        existing.is_active = True
        if data.nickname:
            existing.nickname = data.nickname
        existing.gender = data.gender or existing.gender
        existing.birth_date = data.birth_date or existing.birth_date
        existing.id_card = data.id_card or existing.id_card
        existing.title = data.title or existing.title
        existing.specialty = data.specialty or existing.specialty
        existing.hospital = data.hospital or existing.hospital
        existing.department = data.department or existing.department
        existing.introduction = data.introduction or existing.introduction
        profile = existing
    else:
        profile = DoctorProfile(
            phone=data.phone,
            nickname=data.nickname or "医生",
            gender=data.gender,
            birth_date=data.birth_date,
            id_card=data.id_card,
            title=data.title,
            specialty=data.specialty,
            hospital=data.hospital,
            department=data.department,
            introduction=data.introduction,
        )
        db.add(profile)

    await db.commit()
    await db.refresh(profile)

    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "nickname": profile.nickname,
        "avatar_url": profile.avatar_url,
        "phone": profile.phone,
        "gender": profile.gender,
        "birth_date": profile.birth_date,
            "id_card": profile.id_card,
        "is_bound": profile.user_id is not None,
        "title": profile.title,
        "specialty": profile.specialty,
        "hospital": profile.hospital,
        "department": profile.department,
        "introduction": profile.introduction,
        "is_active": profile.is_active,
        "created_at": profile.created_at,
    }


async def update_doctor_profile(
    db: AsyncSession, doctor_profile_id: int, data: DoctorProfileUpdate
) -> dict:
    """Update an existing doctor's profile by profile id."""
    stmt = (
        select(DoctorProfile, User)
        .outerjoin(User, DoctorProfile.user_id == User.id)
        .where(DoctorProfile.id == doctor_profile_id)
    )
    result = (await db.execute(stmt)).one_or_none()
    if result is None:
        raise NotFoundError("医生不存在")

    profile, user = result
    update_data = data.model_dump(exclude_unset=True)
    is_active = update_data.pop('is_active', None)
    for field, value in update_data.items():
        setattr(profile, field, value)

    if is_active is not None:
        profile.is_active = is_active

    await db.commit()
    await db.refresh(profile)

    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "nickname": profile.nickname,
        "avatar_url": profile.avatar_url or (user.avatar_url if user else None),
        "phone": profile.phone,
        "gender": profile.gender,
        "birth_date": profile.birth_date,
            "id_card": profile.id_card,
        "is_bound": profile.user_id is not None,
        "title": profile.title,
        "specialty": profile.specialty,
        "hospital": profile.hospital,
        "department": profile.department,
        "introduction": profile.introduction,
        "is_active": profile.is_active,
        "created_at": profile.created_at,
    }


async def unbind_doctor(db: AsyncSession, doctor_profile_id: int) -> dict:
    """Unbind a doctor profile from its linked WeChat user."""
    stmt = (
        select(DoctorProfile, User)
        .outerjoin(User, DoctorProfile.user_id == User.id)
        .where(DoctorProfile.id == doctor_profile_id)
    )
    result = (await db.execute(stmt)).one_or_none()
    if result is None:
        raise NotFoundError("医生不存在")

    profile, user = result
    if profile.user_id is None:
        raise NotFoundError("该医生尚未绑定")

    profile.user_id = None
    await db.commit()
    await db.refresh(profile)

    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "nickname": profile.nickname,
        "avatar_url": profile.avatar_url or (user.avatar_url if user else None),
        "phone": profile.phone,
        "gender": profile.gender,
        "birth_date": profile.birth_date,
        "id_card": profile.id_card,
        "is_bound": profile.user_id is not None,
        "title": profile.title,
        "specialty": profile.specialty,
        "hospital": profile.hospital,
        "department": profile.department,
        "introduction": profile.introduction,
        "is_active": profile.is_active,
        "created_at": profile.created_at,
    }


async def revoke_doctor(db: AsyncSession, doctor_profile_id: int) -> None:
    """Revoke doctor authorization by profile id: delete doctor profile and reset user role."""
    profile_stmt = select(DoctorProfile).where(DoctorProfile.id == doctor_profile_id)
    profile = (await db.execute(profile_stmt)).scalar_one_or_none()
    if profile is None:
        raise NotFoundError("医生不存在")

    await db.delete(profile)
    await db.commit()


# ── Admin user management (super admin only) ──


async def get_admins(
    db: AsyncSession, page: int = 1, page_size: int = 20
) -> tuple[list[User], int]:
    """List all admin users."""
    base_filter = [User.role == "admin"]

    total = (await db.execute(
        select(func.count()).select_from(User).where(*base_filter)
    )).scalar() or 0

    stmt = (
        select(User)
        .where(*base_filter)
        .order_by(User.is_super_admin.desc(), User.created_at.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    admins = list(result.scalars().all())
    return admins, total


async def create_admin(
    db: AsyncSession, username: str, password: str, nickname: str | None = None
) -> User:
    """Create a new admin user (normal admin, not super)."""
    existing = (await db.execute(
        select(User).where(User.username == username)
    )).scalar_one_or_none()
    if existing:
        raise AuthError("用户名已存在")

    admin = User(
        nickname=nickname or username,
        role="admin",
        username=username,
        password_hash=hash_password(password),
        is_super_admin=False,
    )
    db.add(admin)
    await db.commit()
    await db.refresh(admin)
    return admin


async def delete_admin(db: AsyncSession, admin_id: int) -> None:
    """Delete an admin user (cannot delete super admin)."""
    stmt = select(User).where(User.id == admin_id, User.role == "admin")
    user = (await db.execute(stmt)).scalar_one_or_none()
    if user is None:
        raise NotFoundError("管理员不存在")
    if user.is_super_admin:
        raise AuthError("不能删除超级管理员")
    await db.delete(user)
    await db.commit()


# ── Private helpers ──


async def _ensure_patient_exists(db: AsyncSession, user_id: int) -> User:
    stmt = select(User).where(User.id == user_id, User.role == "patient")
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None:
        raise NotFoundError("患者不存在")
    return user
