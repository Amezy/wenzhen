import os
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.schemas.chat import ChatRequest, ReportAnalysisRequest
from app.services import chat_service

router = APIRouter(prefix="/api/chat", tags=["chat"])

ALLOWED_FILE_TYPES = {"image/jpeg", "image/png", "application/pdf"}
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


@router.post("/completions")
async def chat_completions(
    body: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Validate session before streaming (exceptions work here)
    session = await chat_service.validate_session(db, current_user.id, body.session_id)

    return StreamingResponse(
        chat_service.chat_completion_stream(db, current_user.id, session, body.content),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/upload-image")
async def upload_chat_image(
    session_id: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload an image to an existing chat session."""
    session = await chat_service.validate_session(db, current_user.id, session_id)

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

    await chat_service.save_image_message(db, current_user.id, session, filename)

    return {"filename": filename}


@router.post("/report-analysis")
async def report_analysis(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Validate file type
    if file.content_type not in ALLOWED_FILE_TYPES:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG 图片或 PDF 文档")

    # Read file content and validate size
    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小不能超过 10MB")

    # Determine extension and report type from content type
    ext_map = {"image/jpeg": "jpg", "image/png": "png", "application/pdf": "pdf"}
    ext = ext_map[file.content_type]
    is_pdf = ext == "pdf"
    filename = f"{uuid.uuid4()}.{ext}"

    # Ensure upload directory exists and save file
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    filepath = os.path.join(settings.UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(file_content)

    # Create analysis session
    report_type = "report_pdf" if is_pdf else "report_image"
    session = await chat_service.create_report_analysis_session(
        db, current_user.id, filename, report_type
    )

    return {"session_uid": session.session_uid, "title": session.title}


@router.post("/report-completions")
async def report_completions(
    body: ReportAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    session = await chat_service.validate_session(db, current_user.id, body.session_id)

    return StreamingResponse(
        chat_service.report_analysis_stream(db, current_user.id, session),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
