import os
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_doctor
from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import ForbiddenError
from app.models.user import User
from app.schemas.exam_record import (
    ExamRecordCreate,
    ExamRecordListResponse,
    ExamRecordResponse,
    ExamRecordUpdate,
)
from app.services import exam_record_service, scan_recognize_service

router = APIRouter(prefix="/api/exam-records", tags=["exam-records"])


@router.post("/recognize")
async def recognize_scan(
    file: UploadFile = File(...),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """L2 扫描识别：上传检查单图片 → 视觉模型提取字段 → 返回结构化建议供医生核对。"""
    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
    return await scan_recognize_service.recognize(db, doctor.id, content, file.content_type)


@router.post("/upload-scan")
async def upload_scan(
    file: UploadFile = File(...),
    _doctor: User = Depends(require_doctor),
):
    """检查结果拍照存档（L1，仅存不识别）。"""
    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = f"exam_{uuid.uuid4().hex[:10]}.{ext}"
    img_dir = os.path.join(settings.UPLOAD_DIR, "exam_records")
    os.makedirs(img_dir, exist_ok=True)
    with open(os.path.join(img_dir, filename), "wb") as f:
        f.write(content)
    return {"url": f"/uploads/exam_records/{filename}"}


# ── 医生端 ──
@router.post("", response_model=ExamRecordResponse)
async def create_record(
    body: ExamRecordCreate,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    return await exam_record_service.create_record(db, doctor.id, body)


@router.get("/doctor", response_model=ExamRecordListResponse)
async def list_for_doctor(
    patient_id: Optional[int] = Query(None),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    items, total = await exam_record_service.list_by_doctor(db, doctor.id, patient_id)
    return {"total": total, "items": items}


@router.put("/{record_id}", response_model=ExamRecordResponse)
async def update_record(
    record_id: int,
    body: ExamRecordUpdate,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    return await exam_record_service.update_record(db, record_id, doctor.id, body)


@router.delete("/{record_id}")
async def delete_record(
    record_id: int,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    await exam_record_service.delete_record(db, record_id, doctor.id)
    return {"ok": True}


# ── 患者端 ──
@router.get("/mine", response_model=ExamRecordListResponse)
async def list_mine(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await exam_record_service.list_by_patient(db, user.id)
    return {"total": total, "items": items}


# ── 详情（双方，校验访问权）──
@router.get("/{record_id}", response_model=ExamRecordResponse)
async def get_record(
    record_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    r = await exam_record_service.get_record(db, record_id)
    if r["patient_id"] != user.id and r["doctor_id"] != user.id:
        raise ForbiddenError("无权访问此检查记录")
    return r
