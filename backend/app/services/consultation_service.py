import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.doctor_profile import DoctorProfile
from app.models.message import Message
from app.models.session import Session
from app.models.user import User


async def get_doctor_list(
    db: AsyncSession, page: int = 1, page_size: int = 20, search: str | None = None
) -> tuple[list[dict], int]:
    """List active doctors with profiles for patient browsing."""
    base_filter = [User.role == "doctor", DoctorProfile.is_active == True]
    if search:
        keyword = f"%{search}%"
        base_filter.append(
            User.nickname.ilike(keyword)
            | DoctorProfile.specialty.ilike(keyword)
            | DoctorProfile.hospital.ilike(keyword)
        )

    total = (await db.execute(
        select(func.count())
        .select_from(User)
        .join(DoctorProfile, DoctorProfile.user_id == User.id)
        .where(*base_filter)
    )).scalar() or 0

    stmt = (
        select(User, DoctorProfile)
        .join(DoctorProfile, DoctorProfile.user_id == User.id)
        .where(*base_filter)
        .order_by(DoctorProfile.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = (await db.execute(stmt)).all()

    items = []
    for user, profile in rows:
        items.append({
            "id": profile.id,
            "user_id": user.id,
            "nickname": user.nickname,
            "avatar_url": user.avatar_url,
            "title": profile.title,
            "specialty": profile.specialty,
            "hospital": profile.hospital,
            "department": profile.department,
            "introduction": profile.introduction,
            "is_active": profile.is_active,
            "created_at": profile.created_at,
        })
    return items, total


async def get_doctor_detail(db: AsyncSession, doctor_user_id: int) -> dict:
    """Get a single doctor's profile for patient viewing."""
    stmt = (
        select(User, DoctorProfile)
        .join(DoctorProfile, DoctorProfile.user_id == User.id)
        .where(
            User.id == doctor_user_id,
            User.role == "doctor",
            DoctorProfile.is_active == True,
        )
    )
    result = (await db.execute(stmt)).one_or_none()
    if result is None:
        raise NotFoundError("医生不存在")

    user, profile = result
    return {
        "id": profile.id,
        "user_id": user.id,
        "nickname": user.nickname,
        "avatar_url": user.avatar_url,
        "title": profile.title,
        "specialty": profile.specialty,
        "hospital": profile.hospital,
        "department": profile.department,
        "introduction": profile.introduction,
        "is_active": profile.is_active,
        "created_at": profile.created_at,
    }


async def create_or_get_session(
    db: AsyncSession, patient_id: int, doctor_id: int
) -> Session:
    """Create a doctor consultation session, or return existing active one."""
    # Verify doctor exists and is active
    doctor_stmt = (
        select(User)
        .join(DoctorProfile, DoctorProfile.user_id == User.id)
        .where(
            User.id == doctor_id,
            User.role == "doctor",
            DoctorProfile.is_active == True,
        )
    )
    doctor = (await db.execute(doctor_stmt)).scalar_one_or_none()
    if doctor is None:
        raise NotFoundError("医生不存在")

    # Check for existing active session between patient and doctor
    existing_stmt = select(Session).where(
        Session.user_id == patient_id,
        Session.doctor_id == doctor_id,
        Session.session_type == "doctor",
        Session.is_deleted == False,
    )
    existing = (await db.execute(existing_stmt)).scalar_one_or_none()
    if existing:
        return existing

    session = Session(
        session_uid=str(uuid.uuid4()),
        user_id=patient_id,
        doctor_id=doctor_id,
        session_type="doctor",
        title=f"与{doctor.nickname}的问诊",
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


async def get_patient_consultations(
    db: AsyncSession, patient_id: int, page: int = 1, page_size: int = 20
) -> tuple[list[Session], int]:
    """List patient's doctor consultation sessions."""
    base_filter = [
        Session.user_id == patient_id,
        Session.session_type == "doctor",
        Session.is_deleted == False,
    ]

    total = (await db.execute(
        select(func.count()).select_from(Session).where(*base_filter)
    )).scalar() or 0

    stmt = (
        select(Session)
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
    sessions = list(result.scalars().all())
    return sessions, total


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
