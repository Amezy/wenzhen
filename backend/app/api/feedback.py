import os
import uuid

from fastapi import APIRouter, Depends, File, Query, UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.schemas.feedback import FeedbackCreate, FeedbackListResponse, FeedbackResponse
from app.services import feedback_service

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse)
async def create_feedback(
    body: FeedbackCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await feedback_service.create_feedback(db, user.id, body)
    return FeedbackResponse(**result)


@router.get("", response_model=FeedbackListResponse)
async def list_my_feedbacks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items, total = await feedback_service.get_user_feedbacks(db, user.id, page, page_size)
    return FeedbackListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[FeedbackResponse(**item) for item in items],
    )


@router.post("/upload-image")
async def upload_feedback_image(
    file: UploadFile = File(...),
    _user: User = Depends(get_current_user),
):
    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")

    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过5MB")

    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = f"fb_{uuid.uuid4().hex[:8]}.{ext}"
    img_dir = os.path.join(settings.UPLOAD_DIR, "feedback")
    os.makedirs(img_dir, exist_ok=True)
    filepath = os.path.join(img_dir, filename)
    with open(filepath, "wb") as f:
        f.write(content)

    return {"url": f"/uploads/feedback/{filename}"}
