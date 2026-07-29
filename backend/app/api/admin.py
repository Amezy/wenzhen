import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import select as sa_select
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin, require_super_admin
from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.models.doctor_profile import DoctorProfile
from app.models.user import User
from app.schemas.article import ArticleCreate, ArticleListResponse, ArticleResponse, ArticleUpdate
from app.schemas.auth import UserProfile
from app.schemas.doctor_profile import (
    DoctorListResponse,
    DoctorProfileCreate,
    DoctorProfileResponse,
    DoctorProfileUpdate,
)
from app.schemas.health_profile import HealthProfileResponse
from app.schemas.message import MessageListResponse, MessageResponse
from app.schemas.session import SessionListResponse, SessionResponse
from app.schemas.feedback import FeedbackListResponse, FeedbackResponse, FeedbackUpdate
from app.schemas.suggested_question import (
    AIGenerateRequest,
    SuggestedQuestionCreate,
    SuggestedQuestionListResponse,
    SuggestedQuestionResponse,
    SuggestedQuestionUpdate,
)
from app.schemas.llm_config import (
    LLMConfigCreate,
    LLMConfigListResponse,
    LLMConfigResponse,
    LLMConfigTestRequest,
    LLMConfigTestResponse,
    LLMConfigUpdate,
    LLMUsageLogListResponse,
    LLMUsageLogResponse,
    LLMUsageStatsResponse,
)
from app.services import admin_service, article_service, feedback_service, suggested_question_service
from app.services import llm_config_service, llm_usage_service

router = APIRouter(prefix="/api/admin", tags=["admin"])


class PatientListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[UserProfile]


class StatsResponse(BaseModel):
    patient_count: int
    doctor_count: int


# ── Dashboard ──


@router.get("/dashboard")
async def get_dashboard(
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    return await admin_service.get_dashboard_stats(db)


# ── Existing endpoints (migrated from doctor.py) ──


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    stats = await admin_service.get_stats(db)
    return StatsResponse(**stats)


@router.get("/patients", response_model=PatientListResponse)
async def list_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=50),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    patients, total = await admin_service.get_patients(db, page, page_size, search)
    return PatientListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[UserProfile.model_validate(p) for p in patients],
    )


@router.get("/patients/{user_id}/profile", response_model=HealthProfileResponse | None)
async def get_patient_profile(
    user_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    profile = await admin_service.get_patient_profile(db, user_id)
    if profile is None:
        return None
    return HealthProfileResponse.model_validate(profile)


@router.get("/patients/{user_id}/sessions", response_model=SessionListResponse)
async def get_patient_sessions(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    sessions, total = await admin_service.get_patient_sessions(db, user_id, page, page_size)
    return SessionListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[SessionResponse.model_validate(s) for s in sessions],
    )


@router.get(
    "/patients/{user_id}/sessions/{session_uid}/messages",
    response_model=MessageListResponse,
)
async def get_patient_messages(
    user_id: int,
    session_uid: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    messages, total = await admin_service.get_patient_messages(
        db, user_id, session_uid, page, page_size
    )
    return MessageListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[MessageResponse.model_validate(m) for m in messages],
    )


# ── New doctor management endpoints ──


@router.get("/doctors", response_model=DoctorListResponse)
async def list_doctors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    items, total = await admin_service.get_doctors(db, page, page_size)
    return DoctorListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[DoctorProfileResponse(**item) for item in items],
    )


@router.post("/doctors", response_model=DoctorProfileResponse)
async def authorize_doctor(
    body: DoctorProfileCreate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await admin_service.authorize_doctor(db, body)
    return DoctorProfileResponse(**result)


@router.put("/doctors/{doctor_id}", response_model=DoctorProfileResponse)
async def update_doctor(
    doctor_id: int,
    body: DoctorProfileUpdate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await admin_service.update_doctor_profile(db, doctor_id, body)
    return DoctorProfileResponse(**result)


@router.post("/doctors/{doctor_id}/unbind", response_model=DoctorProfileResponse)
async def unbind_doctor(
    doctor_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await admin_service.unbind_doctor(db, doctor_id)
    return DoctorProfileResponse(**result)


@router.delete("/doctors/{doctor_id}")
async def revoke_doctor(
    doctor_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await admin_service.revoke_doctor(db, doctor_id)
    return {"message": "医生授权已撤销"}


@router.post("/doctors/{doctor_id}/photo")
async def upload_doctor_photo(
    doctor_id: int,
    file: UploadFile = File(...),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    # Check doctor exists before writing file
    stmt = sa_select(DoctorProfile).where(DoctorProfile.id == doctor_id)
    result = await db.execute(stmt)
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("医生不存在")

    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过5MB")

    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = f"doctor_{doctor_id}_{uuid.uuid4().hex[:8]}.{ext}"
    photo_dir = os.path.join(settings.UPLOAD_DIR, "doctors")
    os.makedirs(photo_dir, exist_ok=True)
    filepath = os.path.join(photo_dir, filename)
    with open(filepath, "wb") as f:
        f.write(content)

    avatar_url = f"/uploads/doctors/{filename}"

    profile.avatar_url = avatar_url
    await db.commit()

    return {"avatar_url": avatar_url}


# ── Admin user management (super admin only) ──


class AdminCreateRequest(BaseModel):
    username: str
    password: str
    nickname: str | None = None


class AdminListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[UserProfile]


@router.get("/admins", response_model=AdminListResponse)
async def list_admins(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    admins, total = await admin_service.get_admins(db, page, page_size)
    return AdminListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[UserProfile.model_validate(a) for a in admins],
    )


@router.post("/admins", response_model=UserProfile)
async def create_admin(
    body: AdminCreateRequest,
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    admin = await admin_service.create_admin(db, body.username, body.password, body.nickname)
    return UserProfile.model_validate(admin)


@router.delete("/admins/{admin_id}")
async def delete_admin(
    admin_id: int,
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    if admin_id == _super.id:
        raise HTTPException(status_code=400, detail="不能删除自己的账号")
    await admin_service.delete_admin(db, admin_id)
    return {"message": "管理员已删除"}


# ── Article management ──


@router.get("/articles", response_model=ArticleListResponse)
async def list_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = Query(None),
    search: str | None = Query(None, max_length=100),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all articles with optional filters."""
    items, total = await article_service.get_articles(
        db, page=page, page_size=page_size, status=status, search=search,
    )
    return ArticleListResponse(
        total=total, page=page, page_size=page_size,
        items=[ArticleResponse(**item) for item in items],
    )


@router.post("/articles", response_model=ArticleResponse)
async def create_article(
    body: ArticleCreate,
    admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Admin creates an article (published directly)."""
    result = await article_service.create_article(db, admin.id, body, status="published")
    return ArticleResponse(**result)


@router.put("/articles/{article_id}", response_model=ArticleResponse)
async def update_article(
    article_id: int,
    body: ArticleUpdate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Admin edits any article."""
    result = await article_service.update_article(db, article_id, body)
    return ArticleResponse(**result)


@router.delete("/articles/{article_id}")
async def delete_article(
    article_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Admin deletes any article."""
    await article_service.delete_article(db, article_id)
    return {"message": "文章已删除"}


@router.post("/articles/{article_id}/images")
async def upload_article_image(
    article_id: int,
    file: UploadFile = File(...),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Admin uploads a content image for an article."""
    existing = await article_service.get_article_by_id(db, article_id)
    if existing is None:
        raise NotFoundError("文章不存在")

    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")

    file_content = await file.read()
    if len(file_content) > 10 * 1024 * 1024:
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
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Admin uploads cover image for an article."""
    existing = await article_service.get_article_by_id(db, article_id)
    if existing is None:
        raise NotFoundError("文章不存在")

    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片")

    file_content = await file.read()
    if len(file_content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过 5MB")

    ext = "png" if file.content_type == "image/png" else "jpg"
    filename = f"cover_{article_id}_{uuid.uuid4().hex[:8]}.{ext}"
    cover_dir = os.path.join(settings.UPLOAD_DIR, "articles")
    os.makedirs(cover_dir, exist_ok=True)
    filepath = os.path.join(cover_dir, filename)
    with open(filepath, "wb") as f:
        f.write(file_content)

    cover_url = f"/uploads/articles/{filename}"
    await article_service.update_article(db, article_id, ArticleUpdate(cover_image_url=cover_url))
    return {"cover_image_url": cover_url}


# ── Suggested questions management ──


@router.get("/questions", response_model=SuggestedQuestionListResponse)
async def list_questions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    items, total = await suggested_question_service.get_questions(db, page, page_size)
    return SuggestedQuestionListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[SuggestedQuestionResponse.model_validate(q) for q in items],
    )


@router.post("/questions", response_model=SuggestedQuestionResponse)
async def create_question(
    body: SuggestedQuestionCreate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    question = await suggested_question_service.create_question(db, body)
    return SuggestedQuestionResponse.model_validate(question)


@router.put("/questions/{question_id}", response_model=SuggestedQuestionResponse)
async def update_question(
    question_id: int,
    body: SuggestedQuestionUpdate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    question = await suggested_question_service.update_question(db, question_id, body)
    return SuggestedQuestionResponse.model_validate(question)


@router.delete("/questions/{question_id}")
async def delete_question(
    question_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await suggested_question_service.delete_question(db, question_id)
    return {"message": "问题已删除"}


class BatchDeleteRequest(BaseModel):
    ids: list[int]


@router.post("/questions/batch-delete")
async def batch_delete_questions(
    body: BatchDeleteRequest,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    count = await suggested_question_service.batch_delete_questions(db, body.ids)
    return {"message": f"已删除 {count} 条", "count": count}


@router.post("/questions/clear-all")
async def clear_all_questions(
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    count = await suggested_question_service.clear_all_questions(db)
    return {"message": f"已清空 {count} 条", "count": count}


@router.post("/questions/ai-generate", response_model=list[SuggestedQuestionResponse])
async def ai_generate_questions(
    body: AIGenerateRequest,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    questions = await suggested_question_service.ai_generate_questions(db, body.count)
    return [SuggestedQuestionResponse.model_validate(q) for q in questions]


@router.post("/articles/{article_id}/approve", response_model=ArticleResponse)
async def approve_article(
    article_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Approve a pending article."""
    result = await article_service.approve_article(db, article_id)
    return ArticleResponse(**result)


@router.post("/articles/{article_id}/reject", response_model=ArticleResponse)
async def reject_article(
    article_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Reject a pending article."""
    result = await article_service.reject_article(db, article_id)
    return ArticleResponse(**result)


@router.post("/articles/{article_id}/publish", response_model=ArticleResponse)
async def publish_article(
    article_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Publish an article (any status → published)."""
    result = await article_service.publish_article(db, article_id)
    return ArticleResponse(**result)


@router.post("/articles/{article_id}/unpublish", response_model=ArticleResponse)
async def unpublish_article(
    article_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Unpublish / take down an article (any status → draft)."""
    result = await article_service.unpublish_article(db, article_id)
    return ArticleResponse(**result)


# ── Feedback management ──


@router.get("/feedback", response_model=FeedbackListResponse)
async def list_feedbacks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = Query(None),
    category: str | None = Query(None),
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    items, total = await feedback_service.get_all_feedbacks(
        db, page=page, page_size=page_size, status=status, category=category,
    )
    return FeedbackListResponse(
        total=total, page=page, page_size=page_size,
        items=[FeedbackResponse(**item) for item in items],
    )


@router.put("/feedback/{feedback_id}", response_model=FeedbackResponse)
async def update_feedback(
    feedback_id: int,
    body: FeedbackUpdate,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await feedback_service.update_feedback(db, feedback_id, body)
    return FeedbackResponse(**result)


@router.delete("/feedback/{feedback_id}")
async def delete_feedback(
    feedback_id: int,
    _admin: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    await feedback_service.delete_feedback(db, feedback_id)
    return {"message": "反馈已删除"}


# ── LLM Config management (super admin only) ──


@router.get("/llm-configs", response_model=LLMConfigListResponse)
async def list_llm_configs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    items, total = await llm_config_service.get_configs(db, page, page_size)
    return LLMConfigListResponse(
        total=total, page=page, page_size=page_size,
        items=[LLMConfigResponse(**item) for item in items],
    )


@router.post("/llm-configs", response_model=LLMConfigResponse)
async def create_llm_config(
    body: LLMConfigCreate,
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await llm_config_service.create_config(db, body)
    return LLMConfigResponse(**result)


@router.put("/llm-configs/{config_id}", response_model=LLMConfigResponse)
async def update_llm_config(
    config_id: int,
    body: LLMConfigUpdate,
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await llm_config_service.update_config(db, config_id, body)
    return LLMConfigResponse(**result)


@router.delete("/llm-configs/{config_id}")
async def delete_llm_config(
    config_id: int,
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    await llm_config_service.delete_config(db, config_id)
    return {"message": "配置已删除"}


@router.post("/llm-configs/{config_id}/activate", response_model=LLMConfigResponse)
async def activate_llm_config(
    config_id: int,
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await llm_config_service.activate_config(db, config_id)
    return LLMConfigResponse(**result)


@router.post("/llm-configs/test", response_model=LLMConfigTestResponse)
async def test_llm_config(
    body: LLMConfigTestRequest,
    _super: User = Depends(require_super_admin),
):
    """Test an LLM config by sending a simple message."""
    from app.services.llm.qwen import QwenService

    service = QwenService(
        api_base=body.api_base,
        api_key=body.api_key,
        model=body.model,
    )
    try:
        response_text = ""
        async for chunk in service.stream([{"role": "user", "content": "你好，请回复'连接成功'"}]):
            response_text += chunk
            if len(response_text) > 50:
                break
        return LLMConfigTestResponse(success=True, message=f"连接成功: {response_text[:50]}")
    except Exception as e:
        return LLMConfigTestResponse(success=False, message=f"连接失败: {str(e)}")


# ── LLM Usage monitoring (super admin only) ──


@router.get("/llm-usage/stats", response_model=LLMUsageStatsResponse)
async def get_llm_usage_stats(
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    stats = await llm_usage_service.get_usage_stats(db)
    return LLMUsageStatsResponse(**stats)


@router.get("/llm-usage/logs", response_model=LLMUsageLogListResponse)
async def list_llm_usage_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    model_name: str | None = Query(None),
    date_from: str | None = Query(None),
    date_to: str | None = Query(None),
    _super: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
):
    items, total = await llm_usage_service.get_usage_logs(
        db, page, page_size, model_name, date_from, date_to,
    )
    return LLMUsageLogListResponse(
        total=total, page=page, page_size=page_size,
        items=[LLMUsageLogResponse.model_validate(log) for log in items],
    )
