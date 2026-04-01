from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.feedback import Feedback
from app.models.user import User


async def create_feedback(
    db: AsyncSession, user_id: int, data: "FeedbackCreate"
) -> dict:
    feedback = Feedback(
        user_id=user_id,
        category=data.category,
        content=data.content,
        images=data.images,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)
    return _to_dict(feedback)


async def get_user_feedbacks(
    db: AsyncSession, user_id: int, page: int = 1, page_size: int = 20
) -> tuple[list[dict], int]:
    filters = [Feedback.user_id == user_id]

    total = (await db.execute(
        select(func.count()).select_from(Feedback).where(*filters)
    )).scalar() or 0

    stmt = (
        select(Feedback)
        .where(*filters)
        .order_by(Feedback.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    feedbacks = result.scalars().all()

    return [_to_dict(f) for f in feedbacks], total


async def get_all_feedbacks(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    status: str | None = None,
    category: str | None = None,
) -> tuple[list[dict], int]:
    filters = []
    if status:
        filters.append(Feedback.status == status)
    if category:
        filters.append(Feedback.category == category)

    total = (await db.execute(
        select(func.count()).select_from(Feedback).where(*filters)
    )).scalar() or 0

    stmt = (
        select(Feedback, User.nickname.label("user_nickname"))
        .outerjoin(User, Feedback.user_id == User.id)
        .where(*filters)
        .order_by(Feedback.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    rows = result.all()

    items = []
    for feedback, user_nickname in rows:
        d = _to_dict(feedback)
        d["user_nickname"] = user_nickname or ""
        items.append(d)
    return items, total


async def update_feedback(
    db: AsyncSession, feedback_id: int, data: "FeedbackUpdate"
) -> dict:
    stmt = select(Feedback).where(Feedback.id == feedback_id)
    result = await db.execute(stmt)
    feedback = result.scalar_one_or_none()
    if feedback is None:
        raise NotFoundError("反馈不存在")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if key in {"status", "admin_reply"}:
            setattr(feedback, key, value)

    feedback.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(feedback)
    return _to_dict(feedback)


async def delete_feedback(db: AsyncSession, feedback_id: int) -> None:
    stmt = select(Feedback).where(Feedback.id == feedback_id)
    result = await db.execute(stmt)
    feedback = result.scalar_one_or_none()
    if feedback is None:
        raise NotFoundError("反馈不存在")
    await db.delete(feedback)
    await db.commit()


def _to_dict(feedback: Feedback) -> dict:
    return {
        "id": feedback.id,
        "user_id": feedback.user_id,
        "user_nickname": None,
        "category": feedback.category,
        "content": feedback.content,
        "images": feedback.images,
        "status": feedback.status,
        "admin_reply": feedback.admin_reply,
        "created_at": feedback.created_at,
        "updated_at": feedback.updated_at,
    }
