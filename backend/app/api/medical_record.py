from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_doctor
from app.core.database import get_db
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.user import User
from app.schemas.medical_record import (
    MedicalRecordCreate,
    MedicalRecordListResponse,
    MedicalRecordResponse,
    MedicalRecordUpdate,
)
from app.services import medical_record_service

router = APIRouter(prefix="/api/medical-records", tags=["medical-records"])


# ── 医生端 ───────────────────────────────────
@router.post("", response_model=MedicalRecordResponse)
async def create_record(
    body: MedicalRecordCreate,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    return await medical_record_service.create_record(db, doctor.id, doctor.nickname, body)


@router.get("/doctor", response_model=MedicalRecordListResponse)
async def list_for_doctor(
    patient_id: Optional[int] = Query(None),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    items, total = await medical_record_service.list_by_doctor(db, doctor.id, patient_id)
    return {"total": total, "items": items}


@router.put("/{record_id}", response_model=MedicalRecordResponse)
async def update_record(
    record_id: int,
    body: MedicalRecordUpdate,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    return await medical_record_service.update_record(db, record_id, doctor.id, body)


@router.delete("/{record_id}")
async def delete_record(
    record_id: int,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    await medical_record_service.delete_record(db, record_id, doctor.id)
    return {"ok": True}


# ── 患者端 ───────────────────────────────────
@router.get("/mine", response_model=MedicalRecordListResponse)
async def list_mine(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await medical_record_service.list_by_patient(db, user.id)
    return {"total": total, "items": items}


# ── 详情（医生和患者都能取，但校验访问权）─────
@router.get("/{record_id}", response_model=MedicalRecordResponse)
async def get_record(
    record_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    r = await medical_record_service.get_record(db, record_id)
    if r["patient_id"] != user.id and r["doctor_id"] != user.id:
        raise ForbiddenError("无权访问此病历")
    return r
