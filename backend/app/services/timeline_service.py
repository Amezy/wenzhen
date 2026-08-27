from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.models.exam_record import ExamRecord
from app.models.exam_reminder import ExamReminder
from app.models.medical_record import MedicalRecord
from app.models.session import Session
from app.models.user import User


def _dt(v) -> datetime | None:
    """统一成 datetime 便于排序（date 补零点）。"""
    if v is None:
        return None
    if isinstance(v, datetime):
        return v
    if isinstance(v, date):
        return datetime(v.year, v.month, v.day)
    return None


async def get_patient_timeline(db: AsyncSession, patient_id: int) -> list[dict]:
    """聚合某患者的 病历 / 检查记录 / 复诊提醒 / 医生问诊，按时间倒序返回统一事件流。

    每个事件：{ type, id, title, subtitle, time, extra }
    type: medical_record | exam_record | exam_reminder | consultation
    """
    events: list[dict] = []

    # 1) 病历
    D = aliased(User)
    mr_rows = (await db.execute(
        select(MedicalRecord, select(D.nickname).where(D.id == MedicalRecord.doctor_id)
               .limit(1).correlate(MedicalRecord).scalar_subquery().label("doctor"))
        .where(MedicalRecord.patient_id == patient_id)
    )).all()
    for r, doctor in mr_rows:
        t = _dt(r.visit_date) or _dt(r.created_at)
        events.append({
            "type": "medical_record",
            "id": r.id,
            "title": "门诊病历",
            "subtitle": r.diagnosis or r.chief_complaint or "",
            "time": t,
            "extra": {"doctor": doctor, "department": r.department},
        })

    # 2) 检查记录
    D2 = aliased(User)
    er_rows = (await db.execute(
        select(ExamRecord, select(D2.nickname).where(D2.id == ExamRecord.doctor_id)
               .limit(1).correlate(ExamRecord).scalar_subquery().label("doctor"))
        .where(ExamRecord.patient_id == patient_id)
    )).all()
    for r, doctor in er_rows:
        t = _dt(r.exam_date) or _dt(r.created_at)
        events.append({
            "type": "exam_record",
            "id": r.id,
            "title": f"检查：{r.exam_name}",
            "subtitle": r.result_summary or "",
            "time": t,
            "extra": {"doctor": doctor, "has_attachments": bool(r.attachments)},
        })

    # 3) 复诊提醒
    D3 = aliased(User)
    rm_rows = (await db.execute(
        select(ExamReminder, select(D3.nickname).where(D3.id == ExamReminder.doctor_id)
               .limit(1).correlate(ExamReminder).scalar_subquery().label("doctor"))
        .where(ExamReminder.patient_id == patient_id, ExamReminder.status != "cancelled")
    )).all()
    for r, doctor in rm_rows:
        events.append({
            "type": "exam_reminder",
            "id": r.id,
            "title": f"复诊提醒：{r.exam_name}",
            "subtitle": r.exam_info or "",
            "time": _dt(r.remind_at),
            "extra": {"doctor": doctor, "status": r.status},
        })

    # 4) 医生问诊会话
    cs_rows = (await db.execute(
        select(Session).where(
            Session.user_id == patient_id,
            Session.session_type == "doctor",
            Session.is_deleted == False,  # noqa: E712
        )
    )).scalars().all()
    for s in cs_rows:
        events.append({
            "type": "consultation",
            "id": s.id,
            "title": "医生问诊",
            "subtitle": s.title or "",
            "time": _dt(s.last_message_at) or _dt(s.created_at),
            "extra": {"session_uid": s.session_uid},
        })

    # 按时间倒序（无时间的排最后）
    events.sort(key=lambda e: (e["time"] is not None, e["time"] or datetime.min), reverse=True)
    return events
