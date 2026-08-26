from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.services import form_template_service

router = APIRouter(prefix="/api/form-templates", tags=["form-templates"])


@router.get("")
async def list_templates(
    department: Optional[str] = Query(None),
    _user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items = await form_template_service.list_templates(db, department)
    return {"total": len(items), "items": items}


@router.get("/{template_id}")
async def get_template(
    template_id: int,
    _user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await form_template_service.get_template(db, template_id)
