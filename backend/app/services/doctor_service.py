from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.health_profile import HealthProfile
from app.models.message import Message
from app.models.session import Session
from app.models.user import User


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

    session_count = (await db.execute(
        select(func.count()).select_from(Session).where(Session.is_deleted == False)
    )).scalar()

    message_count = (await db.execute(
        select(func.count()).select_from(Message)
    )).scalar()

    return {
        "patient_count": patient_count or 0,
        "session_count": session_count or 0,
        "message_count": message_count or 0,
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

    # Find session by uid, verify it belongs to the patient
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


async def _ensure_patient_exists(db: AsyncSession, user_id: int) -> User:
    stmt = select(User).where(User.id == user_id, User.role == "patient")
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None:
        raise NotFoundError("患者不存在")
    return user
