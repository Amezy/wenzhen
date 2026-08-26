import json
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.exam_reminder import ExamReminder
from app.models.user import User

_ALLOWED_STATUS = {"pending", "done", "cancelled"}


def _loads(s: str | None):
    if not s:
        return None
    try:
        return json.loads(s)
    except (ValueError, TypeError):
        return None


def _to_dict(r: ExamReminder, patient_nickname: str | None = None, doctor_nickname: str | None = None) -> dict:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return {
        "id": r.id,
        "patient_id": r.patient_id,
        "doctor_id": r.doctor_id,
        "exam_name": r.exam_name,
        "exam_info": r.exam_info,
        "remind_at": r.remind_at,
        "status": r.status,
        "is_due": r.status == "pending" and r.remind_at is not None and r.remind_at <= now,
        "template_id": r.template_id,
        "form_data": _loads(r.form_data),
        "attachments": _loads(r.attachments),
        "patient_nickname": patient_nickname,
        "doctor_nickname": doctor_nickname,
        "created_at": r.created_at,
    }


async def create_reminder(db: AsyncSession, doctor_id: int, data: "ExamReminderCreate") -> dict:
    # 目标患者需存在（全局租户过滤会限定在本租户内）
    patient = (await db.execute(select(User).where(User.id == data.patient_id))).scalar_one_or_none()
    if patient is None:
        raise NotFoundError("患者不存在")

    reminder = ExamReminder(
        patient_id=data.patient_id,
        doctor_id=doctor_id,
        exam_name=data.exam_name,
        exam_info=data.exam_info,
        template_id=data.template_id,
        form_data=json.dumps(data.form_data, ensure_ascii=False) if data.form_data is not None else None,
        attachments=json.dumps(data.attachments, ensure_ascii=False) if data.attachments else None,
        remind_at=data.remind_at.replace(tzinfo=None) if data.remind_at.tzinfo else data.remind_at,
        status="pending",
    )
    db.add(reminder)
    await db.commit()
    await db.refresh(reminder)
    return _to_dict(reminder)


async def list_by_doctor(db: AsyncSession, doctor_id: int, patient_id: int | None = None) -> tuple[list[dict], int]:
    # 用相关子查询取昵称，避免 aliased outerjoin 与多租户全局过滤冲突
    # （with_loader_criteria 会把条件写成基础表名 users.tenant，而 FROM 里是别名 users_1）
    filters = [ExamReminder.doctor_id == doctor_id]
    if patient_id:
        filters.append(ExamReminder.patient_id == patient_id)

    total = (await db.execute(
        select(func.count()).select_from(ExamReminder).where(*filters)
    )).scalar() or 0

    P = aliased(User)
    patient_nickname_subq = (
        select(P.nickname)
        .where(P.id == ExamReminder.patient_id)
        .limit(1)
        .correlate(ExamReminder)
        .scalar_subquery()
        .label("patient_nickname")
    )
    stmt = (
        select(ExamReminder, patient_nickname_subq)
        .where(*filters)
        .order_by(ExamReminder.remind_at.asc())
    )
    rows = (await db.execute(stmt)).all()
    items = [_to_dict(r, patient_nickname=pn) for r, pn in rows]
    return items, total


async def list_by_patient(db: AsyncSession, patient_id: int) -> tuple[list[dict], int]:
    D = aliased(User)
    doctor_nickname_subq = (
        select(D.nickname)
        .where(D.id == ExamReminder.doctor_id)
        .limit(1)
        .correlate(ExamReminder)
        .scalar_subquery()
        .label("doctor_nickname")
    )
    stmt = (
        select(ExamReminder, doctor_nickname_subq)
        .where(ExamReminder.patient_id == patient_id, ExamReminder.status != "cancelled")
        .order_by(ExamReminder.remind_at.asc())
    )
    rows = (await db.execute(stmt)).all()
    items = [_to_dict(r, doctor_nickname=dn) for r, dn in rows]
    return items, len(items)


async def _get_owned(db: AsyncSession, reminder_id: int, doctor_id: int) -> ExamReminder:
    r = (await db.execute(select(ExamReminder).where(ExamReminder.id == reminder_id))).scalar_one_or_none()
    if r is None:
        raise NotFoundError("提醒不存在")
    if r.doctor_id != doctor_id:
        raise ForbiddenError("只能操作自己创建的提醒")
    return r


async def update_reminder(db: AsyncSession, reminder_id: int, doctor_id: int, data: "ExamReminderUpdate") -> dict:
    r = await _get_owned(db, reminder_id, doctor_id)
    if data.exam_name is not None:
        r.exam_name = data.exam_name
    if data.exam_info is not None:
        r.exam_info = data.exam_info
    if data.remind_at is not None:
        r.remind_at = data.remind_at.replace(tzinfo=None) if data.remind_at.tzinfo else data.remind_at
    if data.status is not None:
        if data.status not in _ALLOWED_STATUS:
            raise ForbiddenError("非法状态")
        r.status = data.status
    if data.form_data is not None:
        r.form_data = json.dumps(data.form_data, ensure_ascii=False)
    if data.attachments is not None:
        r.attachments = json.dumps(data.attachments, ensure_ascii=False)
    await db.commit()
    await db.refresh(r)
    return _to_dict(r)


async def mark_done_by_patient(db: AsyncSession, reminder_id: int, patient_id: int) -> dict:
    r = (await db.execute(select(ExamReminder).where(ExamReminder.id == reminder_id))).scalar_one_or_none()
    if r is None:
        raise NotFoundError("提醒不存在")
    if r.patient_id != patient_id:
        raise ForbiddenError("无权操作")
    r.status = "done"
    await db.commit()
    await db.refresh(r)
    return _to_dict(r)


async def delete_reminder(db: AsyncSession, reminder_id: int, doctor_id: int) -> None:
    r = await _get_owned(db, reminder_id, doctor_id)
    await db.delete(r)
    await db.commit()
