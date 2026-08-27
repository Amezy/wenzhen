import json

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.exam_record import ExamRecord
from app.models.user import User


def _loads(s: str | None):
    if not s:
        return None
    try:
        return json.loads(s)
    except (ValueError, TypeError):
        return None


def _to_dict(r: ExamRecord, patient_nickname: str | None = None, doctor_nickname: str | None = None) -> dict:
    return {
        "id": r.id,
        "patient_id": r.patient_id,
        "doctor_id": r.doctor_id,
        "exam_name": r.exam_name,
        "exam_date": r.exam_date,
        "result_summary": r.result_summary,
        "template_id": r.template_id,
        "form_data": _loads(r.form_data),
        "attachments": _loads(r.attachments),
        "patient_nickname": patient_nickname,
        "doctor_nickname": doctor_nickname,
        "created_at": r.created_at,
    }


async def create_record(db: AsyncSession, doctor_id: int, data) -> dict:
    patient = (await db.execute(select(User).where(User.id == data.patient_id))).scalar_one_or_none()
    if patient is None:
        raise NotFoundError("患者不存在")
    r = ExamRecord(
        patient_id=data.patient_id,
        doctor_id=doctor_id,
        exam_name=data.exam_name,
        exam_date=data.exam_date,
        result_summary=data.result_summary,
        template_id=data.template_id,
        form_data=json.dumps(data.form_data, ensure_ascii=False) if data.form_data is not None else None,
        attachments=json.dumps(data.attachments, ensure_ascii=False) if data.attachments else None,
    )
    db.add(r)
    await db.commit()
    await db.refresh(r)
    return _to_dict(r)


async def _get_owned(db: AsyncSession, record_id: int, doctor_id: int) -> ExamRecord:
    r = (await db.execute(select(ExamRecord).where(ExamRecord.id == record_id))).scalar_one_or_none()
    if r is None:
        raise NotFoundError("检查记录不存在")
    if r.doctor_id != doctor_id:
        raise ForbiddenError("只能操作自己创建的检查记录")
    return r


async def update_record(db: AsyncSession, record_id: int, doctor_id: int, data) -> dict:
    r = await _get_owned(db, record_id, doctor_id)
    if data.exam_name is not None:
        r.exam_name = data.exam_name
    if data.exam_date is not None:
        r.exam_date = data.exam_date
    if data.result_summary is not None:
        r.result_summary = data.result_summary
    if data.form_data is not None:
        r.form_data = json.dumps(data.form_data, ensure_ascii=False)
    if data.attachments is not None:
        r.attachments = json.dumps(data.attachments, ensure_ascii=False)
    await db.commit()
    await db.refresh(r)
    return _to_dict(r)


async def delete_record(db: AsyncSession, record_id: int, doctor_id: int) -> None:
    r = await _get_owned(db, record_id, doctor_id)
    await db.delete(r)
    await db.commit()


async def get_record(db: AsyncSession, record_id: int) -> dict:
    r = (await db.execute(select(ExamRecord).where(ExamRecord.id == record_id))).scalar_one_or_none()
    if r is None:
        raise NotFoundError("检查记录不存在")
    D = aliased(User)
    P = aliased(User)
    doc = (await db.execute(select(D.nickname).where(D.id == r.doctor_id))).scalar()
    pat = (await db.execute(select(P.nickname).where(P.id == r.patient_id))).scalar()
    return _to_dict(r, patient_nickname=pat, doctor_nickname=doc)


async def list_by_doctor(db: AsyncSession, doctor_id: int, patient_id: int | None = None) -> tuple[list[dict], int]:
    filters = [ExamRecord.doctor_id == doctor_id]
    if patient_id:
        filters.append(ExamRecord.patient_id == patient_id)
    total = (await db.execute(select(func.count()).select_from(ExamRecord).where(*filters))).scalar() or 0

    P = aliased(User)
    pn_subq = (
        select(P.nickname).where(P.id == ExamRecord.patient_id).limit(1)
        .correlate(ExamRecord).scalar_subquery().label("patient_nickname")
    )
    stmt = (
        select(ExamRecord, pn_subq).where(*filters)
        .order_by(ExamRecord.exam_date.is_(None), ExamRecord.exam_date.desc(), ExamRecord.created_at.desc())
    )
    rows = (await db.execute(stmt)).all()
    return [_to_dict(r, patient_nickname=pn) for r, pn in rows], total


async def list_by_patient(db: AsyncSession, patient_id: int) -> tuple[list[dict], int]:
    total = (await db.execute(select(func.count()).select_from(ExamRecord).where(ExamRecord.patient_id == patient_id))).scalar() or 0
    D = aliased(User)
    dn_subq = (
        select(D.nickname).where(D.id == ExamRecord.doctor_id).limit(1)
        .correlate(ExamRecord).scalar_subquery().label("doctor_nickname")
    )
    stmt = (
        select(ExamRecord, dn_subq).where(ExamRecord.patient_id == patient_id)
        .order_by(ExamRecord.exam_date.is_(None), ExamRecord.exam_date.desc(), ExamRecord.created_at.desc())
    )
    rows = (await db.execute(stmt)).all()
    return [_to_dict(r, doctor_nickname=dn) for r, dn in rows], total
