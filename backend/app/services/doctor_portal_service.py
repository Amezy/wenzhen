import json
import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy.orm import aliased

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.doctor_profile import DoctorProfile
from app.models.message import Message
from app.models.session import Session
from app.models.user import User


async def _get_doctor_profile_id(db: AsyncSession, user_id: int) -> int:
    """Look up the doctor profile id for a given user."""
    profile = (await db.execute(
        select(DoctorProfile.id).where(
            DoctorProfile.user_id == user_id,
            DoctorProfile.is_active == True,
        )
    )).scalar_one_or_none()
    if profile is None:
        raise NotFoundError("医生档案不存在")
    return profile


async def get_doctor_stats(db: AsyncSession, doctor_id: int) -> dict:
    """Get stats for a specific doctor's consultations."""
    profile_id = await _get_doctor_profile_id(db, doctor_id)

    base_filter = [
        Session.doctor_profile_id == profile_id,
        Session.session_type == "doctor",
        Session.is_deleted == False,
    ]

    consultation_count = (await db.execute(
        select(func.count())
        .select_from(Session)
        .where(*base_filter)
    )).scalar() or 0

    patient_count = (await db.execute(
        select(func.count(func.distinct(Session.user_id)))
        .select_from(Session)
        .where(*base_filter)
    )).scalar() or 0

    message_count = (await db.execute(
        select(func.count())
        .select_from(Message)
        .join(Session, Message.session_id == Session.id)
        .where(*base_filter)
    )).scalar() or 0

    return {
        "consultation_count": consultation_count,
        "patient_count": patient_count,
        "message_count": message_count,
    }


async def get_consultations(
    db: AsyncSession, doctor_id: int, page: int = 1, page_size: int = 20
) -> tuple[list[dict], int]:
    """List consultation sessions for a doctor with patient info and last message."""
    profile_id = await _get_doctor_profile_id(db, doctor_id)

    base_filter = [
        Session.doctor_profile_id == profile_id,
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
    # 最后一条消息的 role：为 'user' 说明是患者最新发言、待医生回复（红点提示）
    LastRole = aliased(Message)
    last_role_subq = (
        select(LastRole.role)
        .where(LastRole.session_id == Session.id)
        .order_by(LastRole.created_at.desc())
        .limit(1)
        .correlate(Session)
        .scalar_subquery()
        .label("last_role")
    )

    # 用相关子查询取患者信息，避免 aliased outerjoin 与多租户全局过滤冲突
    # （with_loader_criteria 会把条件写成基础表名 users.tenant，而 FROM 里是别名 users_1）
    PatientUser = aliased(User)
    patient_nickname_subq = (
        select(PatientUser.nickname)
        .where(PatientUser.id == Session.user_id)
        .limit(1)
        .correlate(Session)
        .scalar_subquery()
        .label("patient_nickname")
    )
    PatientUser2 = aliased(User)
    patient_avatar_subq = (
        select(PatientUser2.avatar_url)
        .where(PatientUser2.id == Session.user_id)
        .limit(1)
        .correlate(Session)
        .scalar_subquery()
        .label("patient_avatar")
    )
    stmt = (
        select(
            Session,
            patient_nickname_subq,
            patient_avatar_subq,
            last_msg_subq,
            last_role_subq,
        )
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
    for session, patient_nickname, patient_avatar, last_message, last_role in rows:
        items.append({
            "id": session.id,
            "session_uid": session.session_uid,
            "title": session.title,
            "message_count": session.message_count,
            "last_message_at": session.last_message_at,
            "last_message": last_message,
            "created_at": session.created_at,
            "patient_id": session.user_id,
            "patient_nickname": patient_nickname or "",
            "patient_avatar": patient_avatar,
            "has_unread": last_role == "user",  # 患者是最后发言者 → 待医生回复
        })
    return items, total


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


async def reply_with_image(
    db: AsyncSession, doctor_id: int, session_uid: str, filename: str
) -> Message:
    """Doctor sends an image message in a consultation session."""
    session = await _get_doctor_session(db, doctor_id, session_uid)

    content = json.dumps({"type": "chat_image", "filename": filename})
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
    profile_id = await _get_doctor_profile_id(db, doctor_id)

    stmt = select(Session).where(
        Session.session_uid == session_uid,
        Session.doctor_profile_id == profile_id,
        Session.session_type == "doctor",
        Session.is_deleted == False,
    )
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    if session is None:
        raise NotFoundError("问诊会话不存在")
    return session
