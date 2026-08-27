from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_doctor
from app.core.database import get_db
from app.models.user import User
from app.services import timeline_service

router = APIRouter(prefix="/api/timeline", tags=["timeline"])


@router.get("/mine")
async def my_timeline(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """患者查看自己的就诊时间线。"""
    events = await timeline_service.get_patient_timeline(db, user.id)
    return {"total": len(events), "items": events}


@router.get("/patient/{patient_id}")
async def patient_timeline(
    patient_id: int,
    _doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """医生查看某患者的就诊时间线（同租户，全局过滤保证隔离）。"""
    events = await timeline_service.get_patient_timeline(db, patient_id)
    return {"total": len(events), "items": events}
