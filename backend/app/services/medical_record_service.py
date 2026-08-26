from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.medical_record import MedicalRecord
from app.models.user import User


def _to_dict(r: MedicalRecord, doctor_nickname: str | None = None, patient_nickname: str | None = None) -> dict:
    return {
        "id": r.id,
        "patient_id": r.patient_id,
        "doctor_id": r.doctor_id,
        "doctor_nickname": doctor_nickname,
        "patient_nickname": patient_nickname,
        "patient_name": r.patient_name,
        "patient_gender": r.patient_gender,
        "patient_age": r.patient_age,
        "card_no": r.card_no,
        "department": r.department,
        "visit_date": r.visit_date,
        "chief_complaint": r.chief_complaint,
        "present_illness": r.present_illness,
        "past_history": r.past_history,
        "examination": r.examination,
        "diagnosis": r.diagnosis,
        "treatment_plan": r.treatment_plan,
        "disposal": r.disposal,
        "advice": r.advice,
        "doctor_signature": r.doctor_signature,
        "created_at": r.created_at,
        "updated_at": r.updated_at,
    }


async def _get_owned(db: AsyncSession, record_id: int, doctor_id: int) -> MedicalRecord:
    r = (await db.execute(select(MedicalRecord).where(MedicalRecord.id == record_id))).scalar_one_or_none()
    if r is None:
        raise NotFoundError("病历不存在")
    if r.doctor_id != doctor_id:
        raise ForbiddenError("只能操作自己创建的病历")
    return r


async def create_record(db: AsyncSession, doctor_id: int, doctor_nickname: str | None, data) -> dict:
    patient = (await db.execute(select(User).where(User.id == data.patient_id))).scalar_one_or_none()
    if patient is None:
        raise NotFoundError("患者不存在")

    payload = data.model_dump(exclude={"patient_id"})
    # 如果医生没填签名，默认用医生昵称
    if not payload.get("doctor_signature"):
        payload["doctor_signature"] = doctor_nickname
    r = MedicalRecord(patient_id=data.patient_id, doctor_id=doctor_id, **payload)
    db.add(r)
    await db.commit()
    await db.refresh(r)
    return _to_dict(r)


async def update_record(db: AsyncSession, record_id: int, doctor_id: int, data) -> dict:
    r = await _get_owned(db, record_id, doctor_id)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(r, k, v)
    await db.commit()
    await db.refresh(r)
    return _to_dict(r)


async def delete_record(db: AsyncSession, record_id: int, doctor_id: int) -> None:
    r = await _get_owned(db, record_id, doctor_id)
    await db.delete(r)
    await db.commit()


async def get_record(db: AsyncSession, record_id: int) -> dict:
    r = (await db.execute(select(MedicalRecord).where(MedicalRecord.id == record_id))).scalar_one_or_none()
    if r is None:
        raise NotFoundError("病历不存在")
    D = aliased(User)
    P = aliased(User)
    doc = (await db.execute(select(D.nickname).where(D.id == r.doctor_id))).scalar()
    pat = (await db.execute(select(P.nickname).where(P.id == r.patient_id))).scalar()
    return _to_dict(r, doctor_nickname=doc, patient_nickname=pat)


async def list_by_doctor(db: AsyncSession, doctor_id: int, patient_id: int | None = None) -> tuple[list[dict], int]:
    """医生查看自己写的病历，可按患者过滤。"""
    filters = [MedicalRecord.doctor_id == doctor_id]
    if patient_id:
        filters.append(MedicalRecord.patient_id == patient_id)

    total = (await db.execute(
        select(func.count()).select_from(MedicalRecord).where(*filters)
    )).scalar() or 0

    # 相关子查询取患者昵称（避免 aliased outerjoin 与多租户全局过滤冲突）
    P = aliased(User)
    patient_nickname_subq = (
        select(P.nickname)
        .where(P.id == MedicalRecord.patient_id)
        .limit(1)
        .correlate(MedicalRecord)
        .scalar_subquery()
        .label("patient_nickname")
    )
    stmt = (
        select(MedicalRecord, patient_nickname_subq)
        .where(*filters)
        # MySQL 不支持 NULLS LAST，用 is_(None) 排序把 NULL 放到末尾
        .order_by(MedicalRecord.visit_date.is_(None), MedicalRecord.visit_date.desc(), MedicalRecord.created_at.desc())
    )
    rows = (await db.execute(stmt)).all()
    items = [_to_dict(r, patient_nickname=pn) for r, pn in rows]
    return items, total


async def list_by_patient(db: AsyncSession, patient_id: int) -> tuple[list[dict], int]:
    """患者查看自己的所有病历。"""
    total = (await db.execute(
        select(func.count()).select_from(MedicalRecord).where(MedicalRecord.patient_id == patient_id)
    )).scalar() or 0

    D = aliased(User)
    doctor_nickname_subq = (
        select(D.nickname)
        .where(D.id == MedicalRecord.doctor_id)
        .limit(1)
        .correlate(MedicalRecord)
        .scalar_subquery()
        .label("doctor_nickname")
    )
    stmt = (
        select(MedicalRecord, doctor_nickname_subq)
        .where(MedicalRecord.patient_id == patient_id)
        .order_by(MedicalRecord.visit_date.is_(None), MedicalRecord.visit_date.desc(), MedicalRecord.created_at.desc())
    )
    rows = (await db.execute(stmt)).all()
    items = [_to_dict(r, doctor_nickname=dn) for r, dn in rows]
    return items, total
