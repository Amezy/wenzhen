from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.message import Message
from app.models.session import Session


async def get_user_sessions(
    db: AsyncSession, user_id: int, page: int = 1, page_size: int = 20
) -> tuple[list[Session], int]:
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
        .order_by(func.isnull(Session.last_message_at), Session.last_message_at.desc(), Session.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    sessions = list(result.scalars().all())
    return sessions, total


async def create_session(
    db: AsyncSession, user_id: int, title: str | None = None
) -> Session:
    session = Session(
        session_uid=str(uuid4()),
        user_id=user_id,
        title=title or "新对话",
    )
    db.add(session)
    await db.flush()
    await db.commit()
    return session


async def delete_session(db: AsyncSession, user_id: int, session_uid: str) -> None:
    session = await _get_session_by_uid(db, session_uid)
    if session.user_id != user_id:
        raise ForbiddenError("无权删除此会话")
    session.is_deleted = True
    await db.flush()
    await db.commit()


async def get_session_messages(
    db: AsyncSession, user_id: int, session_uid: str, page: int = 1, page_size: int = 20
) -> tuple[list[Message], int]:
    session = await _get_session_by_uid(db, session_uid)
    if session.user_id != user_id:
        raise ForbiddenError("无权查看此会话")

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


async def get_session_by_uid(db: AsyncSession, user_id: int, session_uid: str) -> Session:
    session = await _get_session_by_uid(db, session_uid)
    if session.user_id != user_id:
        raise ForbiddenError("无权访问此会话")
    return session


async def _get_session_by_uid(db: AsyncSession, session_uid: str) -> Session:
    stmt = select(Session).where(Session.session_uid == session_uid, Session.is_deleted == False)
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    if session is None:
        raise NotFoundError("会话不存在")
    return session
