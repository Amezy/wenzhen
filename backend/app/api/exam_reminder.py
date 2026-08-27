from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_doctor
from app.core.database import get_db
from app.models.user import User
from app.schemas.exam_reminder import (
    ExamReminderCreate,
    ExamReminderListResponse,
    ExamReminderResponse,
    ExamReminderUpdate,
)
from app.services import exam_reminder_service

router = APIRouter(prefix="/api/exam-reminders", tags=["exam-reminders"])


# ── 医生端 ──────────────────────────────────────────────
@router.post("", response_model=ExamReminderResponse)
async def create_reminder(
    body: ExamReminderCreate,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    return await exam_reminder_service.create_reminder(db, doctor.id, body)


@router.get("/doctor", response_model=ExamReminderListResponse)
async def list_for_doctor(
    patient_id: Optional[int] = Query(None),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    items, total = await exam_reminder_service.list_by_doctor(db, doctor.id, patient_id)
    return {"total": total, "items": items}


@router.put("/{reminder_id}", response_model=ExamReminderResponse)
async def update_reminder(
    reminder_id: int,
    body: ExamReminderUpdate,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    return await exam_reminder_service.update_reminder(db, reminder_id, doctor.id, body)


@router.delete("/{reminder_id}")
async def delete_reminder(
    reminder_id: int,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    await exam_reminder_service.delete_reminder(db, reminder_id, doctor.id)
    return {"ok": True}


# ── 患者端 ──────────────────────────────────────────────
@router.get("/mine", response_model=ExamReminderListResponse)
async def list_mine(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await exam_reminder_service.list_by_patient(db, user.id)
    return {"total": total, "items": items}


@router.post("/{reminder_id}/done", response_model=ExamReminderResponse)
async def mark_done(
    reminder_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await exam_reminder_service.mark_done_by_patient(db, reminder_id, user.id)
