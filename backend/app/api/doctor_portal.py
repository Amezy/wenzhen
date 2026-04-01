import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_doctor
from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.user import User
from app.schemas.article import ArticleCreate, ArticleListResponse, ArticleResponse, ArticleUpdate
from app.schemas.message import MessageListResponse, MessageResponse
from app.schemas.session import DoctorConsultationSessionListResponse, DoctorConsultationSessionResponse, SessionListResponse, SessionResponse
from app.services import article_service, doctor_portal_service

router = APIRouter(prefix="/api/doctor-portal", tags=["doctor-portal"])

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


class DoctorStatsResponse(BaseModel):
    consultation_count: int
    patient_count: int
    message_count: int


class ReplyRequest(BaseModel):
    content: str


@router.get("/stats", response_model=DoctorStatsResponse)
async def get_stats(
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    stats = await doctor_portal_service.get_doctor_stats(db, doctor.id)
    return DoctorStatsResponse(**stats)


@router.get("/consultations", response_model=DoctorConsultationSessionListResponse)
async def list_consultations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    items, total = await doctor_portal_service.get_consultations(
        db, doctor.id, page, page_size
    )
    return DoctorConsultationSessionListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[DoctorConsultationSessionResponse(**item) for item in items],
    )


@router.get(
    "/consultations/{session_uid}/messages",
    response_model=MessageListResponse,
)
async def get_messages(
    session_uid: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    messages, total = await doctor_portal_service.get_consultation_messages(
        db, doctor.id, session_uid, page, page_size
    )
    return MessageListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[MessageResponse.model_validate(m) for m in messages],
    )


@router.post(
    "/consultations/{session_uid}/reply",
    response_model=MessageResponse,
)
async def reply_to_consultation(
    session_uid: str,
    body: ReplyRequest,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    message = await doctor_portal_service.reply_to_consultation(
        db, doctor.id, session_uid, body.content
    )
    return MessageResponse.model_validate(message)


@router.post(
    "/consultations/{session_uid}/upload-image",
    response_model=MessageResponse,
)
async def upload_consultation_image(
    session_uid: str,
    file: UploadFile = File(...),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Doctor uploads an image in a consultation session."""
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")

    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小不能超过 10MB")

    ext_map = {"image/jpeg": "jpg", "image/png": "png"}
    ext = ext_map[file.content_type]
    filename = f"{uuid.uuid4()}.{ext}"

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    filepath = os.path.join(settings.UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(file_content)

    message = await doctor_portal_service.reply_with_image(
        db, doctor.id, session_uid, filename
    )
    return MessageResponse.model_validate(message)


# ── Article management ──


@router.get("/articles", response_model=ArticleListResponse)
async def list_my_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = Query(None),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """List doctor's own articles."""
    items, total = await article_service.get_articles(
        db, page=page, page_size=page_size, status=status, author_id=doctor.id,
    )
    return ArticleListResponse(
        total=total, page=page, page_size=page_size,
        items=[ArticleResponse(**item) for item in items],
    )


@router.get("/articles/published", response_model=ArticleListResponse)
async def list_published_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: str | None = Query(None),
    search: str | None = Query(None, max_length=100),
    _doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """List all published articles for doctor browsing."""
    items, total = await article_service.get_articles(
        db, page=page, page_size=page_size, status="published",
        category=category, search=search,
    )
    return ArticleListResponse(
        total=total, page=page, page_size=page_size,
        items=[ArticleResponse(**item) for item in items],
    )


@router.get("/articles/{article_id}", response_model=ArticleResponse)
async def get_my_article(
    article_id: int,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Get doctor's own article by ID (any status)."""
    existing = await article_service.get_article_by_id(db, article_id)
    if existing is None:
        raise NotFoundError("文章不存在")
    if existing["author_id"] != doctor.id:
        raise ForbiddenError("只能查看自己的文章")
    return ArticleResponse(**existing)


@router.post("/articles", response_model=ArticleResponse)
async def create_article(
    body: ArticleCreate,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Create a new article as draft."""
    result = await article_service.create_article(db, doctor.id, body, status="draft")
    return ArticleResponse(**result)


@router.put("/articles/{article_id}", response_model=ArticleResponse)
async def update_my_article(
    article_id: int,
    body: ArticleUpdate,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Edit own article."""
    existing = await article_service.get_article_by_id(db, article_id)
    if existing is None:
        raise NotFoundError("文章不存在")
    if existing["author_id"] != doctor.id:
        raise ForbiddenError("只能编辑自己的文章")
    result = await article_service.update_article(db, article_id, body)
    return ArticleResponse(**result)


@router.delete("/articles/{article_id}")
async def delete_my_article(
    article_id: int,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Delete own article."""
    existing = await article_service.get_article_by_id(db, article_id)
    if existing is None:
        raise NotFoundError("文章不存在")
    if existing["author_id"] != doctor.id:
        raise ForbiddenError("只能删除自己的文章")
    await article_service.delete_article(db, article_id)
    return {"message": "文章已删除"}


@router.post("/articles/{article_id}/submit", response_model=ArticleResponse)
async def submit_article(
    article_id: int,
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Submit article for review."""
    result = await article_service.submit_for_review(db, article_id, doctor.id)
    return ArticleResponse(**result)


@router.post("/articles/{article_id}/images")
async def upload_article_image(
    article_id: int,
    file: UploadFile = File(...),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Upload a content image for an article."""
    existing = await article_service.get_article_by_id(db, article_id)
    if existing is None:
        raise NotFoundError("文章不存在")
    if existing["author_id"] != doctor.id:
        raise ForbiddenError("只能编辑自己的文章")

    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")

    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小不能超过 10MB")

    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = f"article_{article_id}_{uuid.uuid4().hex[:8]}.{ext}"
    img_dir = os.path.join(settings.UPLOAD_DIR, "articles")
    os.makedirs(img_dir, exist_ok=True)
    filepath = os.path.join(img_dir, filename)
    with open(filepath, "wb") as f:
        f.write(file_content)

    return {"url": f"/uploads/articles/{filename}"}


@router.post("/articles/{article_id}/cover")
async def upload_article_cover(
    article_id: int,
    file: UploadFile = File(...),
    doctor: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Upload cover image for an article."""
    existing = await article_service.get_article_by_id(db, article_id)
    if existing is None:
        raise NotFoundError("文章不存在")
    if existing["author_id"] != doctor.id:
        raise ForbiddenError("只能编辑自己的文章")

    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")

    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小不能超过 10MB")

    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = f"article_{article_id}_{uuid.uuid4().hex[:8]}.{ext}"
    cover_dir = os.path.join(settings.UPLOAD_DIR, "articles")
    os.makedirs(cover_dir, exist_ok=True)
    filepath = os.path.join(cover_dir, filename)
    with open(filepath, "wb") as f:
        f.write(file_content)

    cover_url = f"/uploads/articles/{filename}"
    await article_service.update_article(db, article_id, ArticleUpdate(cover_image_url=cover_url))
    return {"cover_image_url": cover_url}
