import os
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_doctor
from app.core.config import settings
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


@router.post("/upload-scan")
async def upload_scan(
    file: UploadFile = File(...),
    _doctor: User = Depends(require_doctor),
):
    """拍照存档：上传检查表扫描/拍照原图（L1，不做识别）。"""
    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = f"exam_{uuid.uuid4().hex[:10]}.{ext}"
    img_dir = os.path.join(settings.UPLOAD_DIR, "exam_reminders")
    os.makedirs(img_dir, exist_ok=True)
    with open(os.path.join(img_dir, filename), "wb") as f:
        f.write(content)
    return {"url": f"/uploads/exam_reminders/{filename}"}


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
