import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.message import Message
from app.models.session import Session
from app.models.user import User


async def get_doctor_stats(db: AsyncSession, doctor_id: int) -> dict:
    """Get stats for a specific doctor's consultations."""
    consultation_count = (await db.execute(
        select(func.count())
        .select_from(Session)
        .where(
            Session.doctor_id == doctor_id,
            Session.session_type == "doctor",
            Session.is_deleted == False,
        )
    )).scalar() or 0

    patient_count = (await db.execute(
        select(func.count(func.distinct(Session.user_id)))
        .select_from(Session)
        .where(
            Session.doctor_id == doctor_id,
            Session.session_type == "doctor",
            Session.is_deleted == False,
        )
    )).scalar() or 0

    message_count = (await db.execute(
        select(func.count())
        .select_from(Message)
        .join(Session, Message.session_id == Session.id)
        .where(
            Session.doctor_id == doctor_id,
            Session.session_type == "doctor",
            Session.is_deleted == False,
        )
    )).scalar() or 0

    return {
        "consultation_count": consultation_count,
        "patient_count": patient_count,
        "message_count": message_count,
    }


async def get_consultations(
    db: AsyncSession, doctor_id: int, page: int = 1, page_size: int = 20
) -> tuple[list[Session], int]:
    """List consultation sessions for a doctor."""
    base_filter = [
        Session.doctor_id == doctor_id,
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


async def get_consultation_messages(
    db: AsyncSession, doctor_id: int, session_uid: str, page: int = 1, page_size: int = 20
) -> tuple[list[Message], int]:
    """Get messages for a doctor's consultation session."""
    session = await _get_doctor_session(db, doctor_id, session_uid)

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


async def reply_to_consultation(
    db: AsyncSession, doctor_id: int, session_uid: str, content: str
) -> Message:
    """Doctor sends a reply to a consultation session."""
    session = await _get_doctor_session(db, doctor_id, session_uid)

    message = Message(
        message_uid=str(uuid.uuid4()),
        session_id=session.id,
        user_id=doctor_id,
        role="assistant",
        content=content,
    )
    db.add(message)

    session.message_count = (session.message_count or 0) + 1
    session.last_message_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(message)
    return message


async def _get_doctor_session(
    db: AsyncSession, doctor_id: int, session_uid: str
) -> Session:
    """Verify and return a session that belongs to the given doctor."""
    stmt = select(Session).where(
        Session.session_uid == session_uid,
        Session.doctor_id == doctor_id,
        Session.session_type == "doctor",
        Session.is_deleted == False,
    )
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    if session is None:
        raise NotFoundError("问诊会话不存在")
    return session
