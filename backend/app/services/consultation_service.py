import json
import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy.orm import aliased

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.doctor_profile import DoctorProfile
from app.models.health_profile import HealthProfile
from app.models.message import Message
from app.models.session import Session
from app.models.user import User


async def get_doctor_list(
    db: AsyncSession, page: int = 1, page_size: int = 20, search: str | None = None
) -> tuple[list[dict], int]:
    """List active doctors with profiles for patient browsing."""
    base_filter = [DoctorProfile.is_active == True]
    if search:
        keyword = f"%{search}%"
        base_filter.append(
            DoctorProfile.nickname.ilike(keyword)
            | DoctorProfile.specialty.ilike(keyword)
            | DoctorProfile.hospital.ilike(keyword)
        )

    total = (await db.execute(
        select(func.count())
        .select_from(DoctorProfile)
        .where(*base_filter)
    )).scalar() or 0

    stmt = (
        select(DoctorProfile, User)
        .outerjoin(User, DoctorProfile.user_id == User.id)
        .where(*base_filter)
        .order_by(DoctorProfile.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = (await db.execute(stmt)).all()

    items = []
    for profile, user in rows:
        items.append({
            "id": profile.id,
            "user_id": profile.user_id,
            "nickname": profile.nickname,
            "avatar_url": profile.avatar_url or (user.avatar_url if user else None),
            "title": profile.title,
            "specialty": profile.specialty,
            "hospital": profile.hospital,
            "department": profile.department,
            "introduction": profile.introduction,
            "is_active": profile.is_active,
            "created_at": profile.created_at,
        })
    return items, total


async def get_doctor_detail(db: AsyncSession, doctor_id: int) -> dict:
    """Get a single doctor's profile for patient viewing (by profile id)."""
    stmt = (
        select(DoctorProfile, User)
        .outerjoin(User, DoctorProfile.user_id == User.id)
        .where(
            DoctorProfile.id == doctor_id,
            DoctorProfile.is_active == True,
        )
    )
    result = (await db.execute(stmt)).one_or_none()
    if result is None:
        raise NotFoundError("医生不存在")

    profile, user = result
    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "nickname": profile.nickname,
        "avatar_url": profile.avatar_url or (user.avatar_url if user else None),
        "title": profile.title,
        "specialty": profile.specialty,
        "hospital": profile.hospital,
        "department": profile.department,
        "introduction": profile.introduction,
        "is_active": profile.is_active,
        "created_at": profile.created_at,
    }


async def check_health_profile(db: AsyncSession, patient_id: int) -> bool:
    """Check if patient has a health profile with basic info filled."""
    stmt = select(HealthProfile).where(HealthProfile.user_id == patient_id)
    profile = (await db.execute(stmt)).scalar_one_or_none()
    if profile is None:
        return False
    # Require at least gender and birth_date
    return bool(profile.gender and profile.birth_date)


async def create_or_get_session(
    db: AsyncSession, patient_id: int, doctor_profile_id: int
) -> Session:
    """Create a doctor consultation session, or return existing active one."""
    # Verify patient has completed health profile
    has_profile = await check_health_profile(db, patient_id)
    if not has_profile:
        raise ForbiddenError("请先完善健康档案（至少填写性别和出生日期）后再发起问诊")

    # Verify doctor exists and is active (by profile id)
    doctor_profile = (await db.execute(
        select(DoctorProfile).where(
            DoctorProfile.id == doctor_profile_id,
            DoctorProfile.is_active == True,
        )
    )).scalar_one_or_none()
    if doctor_profile is None:
        raise NotFoundError("医生不存在")

    # Check for existing active session between patient and this doctor profile
    existing_stmt = select(Session).where(
        Session.user_id == patient_id,
        Session.doctor_profile_id == doctor_profile_id,
        Session.session_type == "doctor",
        Session.is_deleted == False,
    )
    existing = (await db.execute(existing_stmt)).scalar_one_or_none()
    if existing:
        return existing

    session = Session(
        session_uid=str(uuid.uuid4()),
        user_id=patient_id,
        doctor_id=doctor_profile.user_id,  # may be None for unbound doctors
        doctor_profile_id=doctor_profile_id,
        session_type="doctor",
        title=f"与{doctor_profile.nickname}的问诊",
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


async def send_message(
    db: AsyncSession, patient_id: int, session_uid: str, content: str
) -> Message:
    """Patient sends a message in a consultation session."""
    session = await _get_patient_session(db, patient_id, session_uid)

    message = Message(
        message_uid=str(uuid.uuid4()),
        session_id=session.id,
        user_id=patient_id,
        role="user",
        content=content,
    )
    db.add(message)

    session.message_count = (session.message_count or 0) + 1
    session.last_message_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(message)
    return message


async def send_image_message(
    db: AsyncSession, patient_id: int, session_uid: str, filename: str
) -> Message:
    """Patient sends an image message in a consultation session."""
    session = await _get_patient_session(db, patient_id, session_uid)

    content = json.dumps({"type": "chat_image", "filename": filename})
    message = Message(
        message_uid=str(uuid.uuid4()),
        session_id=session.id,
        user_id=patient_id,
        role="user",
        content=content,
    )
    db.add(message)

    session.message_count = (session.message_count or 0) + 1
    session.last_message_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(message)
    return message


async def get_patient_consultations(
    db: AsyncSession, patient_id: int, page: int = 1, page_size: int = 20
) -> tuple[list[dict], int]:
    """List patient's doctor consultation sessions with doctor info."""
    base_filter = [
        Session.user_id == patient_id,
        Session.session_type == "doctor",
        Session.is_deleted == False,
    ]

    total = (await db.execute(
        select(func.count()).select_from(Session).where(*base_filter)
    )).scalar() or 0

    # Subquery for last message content per session
    LastMsg = aliased(Message)
    last_msg_subq = (
        select(LastMsg.content)
        .where(LastMsg.session_id == Session.id)
        .order_by(LastMsg.created_at.desc())
        .limit(1)
        .correlate(Session)
        .scalar_subquery()
        .label("last_message")
    )

    DoctorUser = aliased(User)
    stmt = (
        select(
            Session,
            DoctorProfile.nickname.label("doctor_nickname"),
            func.coalesce(DoctorProfile.avatar_url, DoctorUser.avatar_url).label("doctor_avatar"),
            DoctorProfile.specialty.label("doctor_specialty"),
            last_msg_subq,
        )
        .outerjoin(DoctorProfile, DoctorProfile.id == Session.doctor_profile_id)
        .outerjoin(DoctorUser, Session.doctor_id == DoctorUser.id)
        .where(*base_filter)
        .order_by(
            Session.last_message_at.is_(None),
            Session.last_message_at.desc(),
            Session.created_at.desc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    rows = result.all()

    items = []
    for session, doctor_nickname, doctor_avatar, doctor_specialty, last_message in rows:
        items.append({
            "id": session.id,
            "session_uid": session.session_uid,
            "title": session.title,
            "message_count": session.message_count,
            "last_message_at": session.last_message_at,
            "last_message": last_message,
            "created_at": session.created_at,
            "doctor_nickname": doctor_nickname or "",
            "doctor_avatar": doctor_avatar,
            "doctor_specialty": doctor_specialty,
        })
    return items, total


async def get_messages(
    db: AsyncSession, patient_id: int, session_uid: str, page: int = 1, page_size: int = 20
) -> tuple[list[Message], int]:
    """Get messages for a patient's consultation session."""
    session = await _get_patient_session(db, patient_id, session_uid)

    total = (await db.execute(
        select(func.count()).select_from(Message).where(Message.session_id == session.id)
    )).scalar() or 0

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


async def _get_patient_session(
    db: AsyncSession, patient_id: int, session_uid: str
) -> Session:
    """Verify and return a doctor-consultation session belonging to the patient."""
    stmt = select(Session).where(
        Session.session_uid == session_uid,
        Session.user_id == patient_id,
        Session.session_type == "doctor",
        Session.is_deleted == False,
    )
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    if session is None:
        raise NotFoundError("问诊会话不存在")
    return session
