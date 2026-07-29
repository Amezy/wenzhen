import base64
import json
import os
from collections.abc import AsyncGenerator
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.health_profile import HealthProfile
from app.models.message import Message
from app.models.session import Session
from app.services.llm.qwen import get_llm_service
from app.services.llm_usage_service import log_usage

SYSTEM_PROMPT = (
    "你是智益康的智能健康问诊助手。"
    "你可以解答用户关于健康知识、用药咨询、饮食建议、运动方案、日常保健等方面的问题。"
    "请用专业、准确、通俗易懂的语言回答用户的问题。"
    "重要提示：你的回答仅供参考，不能替代专业医生的诊断和治疗建议，如有严重症状请及时就医。"
)

REPORT_ANALYSIS_PROMPT = (
    "你是智益康的医疗报告分析助手。"
    "用户将上传一份医疗检验报告（图片或PDF文本），请你仔细分析报告中的各项指标，包括但不限于：\n"
    "1. 识别报告类型（血常规、尿常规、肝功能、肾功能、血脂、血糖等）\n"
    "2. 逐项列出关键指标及其数值，标注哪些指标异常（偏高↑或偏低↓）\n"
    "3. 用通俗易懂的语言解释异常指标的临床意义\n"
    "4. 给出综合健康建议和注意事项\n"
    "5. 如有严重异常，提醒用户及时就医\n\n"
    "请以清晰的结构化格式输出分析结果。"
    "重要提示：你的分析仅供参考，不能替代专业医生的诊断和治疗建议。"
)


async def _get_profile_context(db: AsyncSession, user_id: int) -> str:
    """Fetch user health profile and build a context string for the LLM."""
    stmt = select(HealthProfile).where(HealthProfile.user_id == user_id)
    result = await db.execute(stmt)
    profile = result.scalar_one_or_none()
    if profile is None:
        return ""

    parts = []
    if profile.height:
        parts.append(f"身高：{profile.height}cm")
    if profile.weight:
        parts.append(f"体重：{profile.weight}kg")
    if profile.bmi:
        parts.append(f"BMI：{profile.bmi}")
    if profile.blood_type:
        parts.append(f"血型：{profile.blood_type}")
    if profile.chronic_diseases:
        parts.append(f"既往疾病：{profile.chronic_diseases}")
    if profile.allergies:
        parts.append(f"过敏史：{profile.allergies}")
    if profile.current_medications:
        parts.append(f"当前用药：{profile.current_medications}")
    if profile.medical_history:
        parts.append(f"既往病史：{profile.medical_history}")
    if profile.recent_reports:
        parts.append(f"近期检查：{profile.recent_reports}")
    if profile.diet_habits:
        parts.append(f"饮食习惯：{profile.diet_habits}")
    if profile.exercise_frequency:
        parts.append(f"运动频率：{profile.exercise_frequency}")
    if profile.sleep_quality:
        parts.append(f"睡眠质量：{profile.sleep_quality}")
    if profile.smoking is not None:
        parts.append(f"吸烟：{'是' if profile.smoking else '否'}")
    if profile.drinking is not None:
        parts.append(f"饮酒：{'是' if profile.drinking else '否'}")
    if profile.notes:
        parts.append(f"备注：{profile.notes}")

    if not parts:
        return ""
    return "\n\n【用户健康档案】\n" + "\n".join(parts) + "\n\n请结合以上健康档案信息，为用户提供更有针对性的回答。"


def _read_image_as_base64(filename: str) -> str | None:
    """Read an image file from the upload directory and return base64 encoded string."""
    filepath = os.path.join(settings.UPLOAD_DIR, filename)
    if not os.path.isfile(filepath):
        return None
    with open(filepath, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def _get_image_mime_type(filename: str) -> str:
    """Get MIME type based on file extension."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    mime_map = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png"}
    return mime_map.get(ext, "image/jpeg")


def _build_vision_content(text: str, image_b64: str, mime_type: str) -> list[dict]:
    """Build OpenAI-compatible vision message content array."""
    return [
        {"type": "text", "text": text},
        {
            "type": "image_url",
            "image_url": {"url": f"data:{mime_type};base64,{image_b64}"},
        },
    ]


def _parse_pdf(filename: str) -> dict | None:
    """Parse PDF: extract text if text-based, or render pages as images if scanned.

    Returns:
        {"mode": "text", "content": "..."} for text-based PDFs
        {"mode": "vision", "images": ["base64...", ...]} for scanned/image PDFs
        None if file not found or parsing fails
    """
    import fitz

    filepath = os.path.join(settings.UPLOAD_DIR, filename)
    if not os.path.isfile(filepath):
        return None
    try:
        doc = fitz.open(filepath)
        # Try text extraction first
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        full_text = "\n".join(text_parts).strip()

        # If sufficient text extracted, use text mode
        if len(full_text) >= 50:
            doc.close()
            return {"mode": "text", "content": full_text}

        # Scanned PDF or image-based: render each page as image
        images = []
        for page in doc:
            pix = page.get_pixmap(dpi=200)
            img_bytes = pix.tobytes("png")
            img_b64 = base64.b64encode(img_bytes).decode("utf-8")
            images.append(img_b64)
            if len(images) >= 5:  # Limit to 5 pages to control token usage
                break
        doc.close()

        if not images:
            return None
        return {"mode": "vision", "images": images}
    except Exception:
        return None


async def validate_session(db: AsyncSession, user_id: int, session_uid: str) -> Session:
    stmt = select(Session).where(Session.session_uid == session_uid, Session.is_deleted == False)
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    if session is None:
        raise NotFoundError("会话不存在")
    if session.user_id != user_id:
        raise ForbiddenError("无权访问此会话")
    return session


async def save_image_message(
    db: AsyncSession, user_id: int, session: Session, filename: str
) -> None:
    """Save a user message containing an uploaded chat image."""
    user_msg_content = json.dumps(
        {"type": "chat_image", "filename": filename}, ensure_ascii=False
    )
    user_msg = Message(
        message_uid=str(uuid4()),
        session_id=session.id,
        user_id=user_id,
        role="user",
        content=user_msg_content,
    )
    db.add(user_msg)
    session.message_count = (session.message_count or 0) + 1
    session.last_message_at = datetime.now(timezone.utc)
    await db.commit()


async def create_report_analysis_session(
    db: AsyncSession, user_id: int, filename: str, report_type: str = "report_image"
) -> Session:
    """Create a new session for report analysis and save the initial user message."""
    session_uid = str(uuid4())
    session = Session(
        session_uid=session_uid,
        user_id=user_id,
        title="报告分析",
        message_count=1,
        last_message_at=datetime.now(timezone.utc),
    )
    db.add(session)
    await db.flush()

    user_msg_content = json.dumps(
        {"type": report_type, "filename": filename}, ensure_ascii=False
    )
    user_msg = Message(
        message_uid=str(uuid4()),
        session_id=session.id,
        user_id=user_id,
        role="user",
        content=user_msg_content,
    )
    db.add(user_msg)
    await db.commit()

    return session


async def report_analysis_stream(
    db: AsyncSession, user_id: int, session: Session
) -> AsyncGenerator[str, None]:
    """Stream report analysis: read the report from the user's first message, build messages, and stream."""
    # Fetch the first user message in this session to get the report info
    msg_stmt = (
        select(Message)
        .where(Message.session_id == session.id, Message.role == "user")
        .order_by(Message.created_at.asc())
        .limit(1)
    )
    msg_result = await db.execute(msg_stmt)
    first_msg = msg_result.scalar_one_or_none()

    if first_msg is None:
        error_data = json.dumps(
            {"content": "未找到报告信息", "done": True, "message_id": None},
            ensure_ascii=False,
        )
        yield f"data: {error_data}\n\n"
        return

    try:
        msg_data = json.loads(first_msg.content)
        filename = msg_data["filename"]
        report_type = msg_data.get("type", "report_image")
    except (json.JSONDecodeError, KeyError):
        error_data = json.dumps(
            {"content": "报告信息格式错误", "done": True, "message_id": None},
            ensure_ascii=False,
        )
        yield f"data: {error_data}\n\n"
        return

    # Build system prompt with user health profile
    profile_context = await _get_profile_context(db, user_id)
    report_system_prompt = REPORT_ANALYSIS_PROMPT + profile_context

    # Build LLM messages based on report type
    use_vision = False

    if report_type == "report_pdf":
        # PDF: try text extraction, fallback to page-as-image for scanned PDFs
        pdf_result = _parse_pdf(filename)
        if pdf_result is None:
            error_data = json.dumps(
                {"content": "PDF文件不存在或无法解析", "done": True, "message_id": None},
                ensure_ascii=False,
            )
            yield f"data: {error_data}\n\n"
            return

        if pdf_result["mode"] == "text":
            # Text-based PDF: send extracted text to text model
            llm_messages = [
                {"role": "system", "content": report_system_prompt},
                {"role": "user", "content": f"以下是我的体检报告内容：\n\n{pdf_result['content']}"},
            ]
        else:
            # Scanned PDF: send page images to vision model
            use_vision = True
            content_parts: list[dict] = [{"type": "text", "text": "请分析这份医疗检验报告（PDF共{}页）".format(len(pdf_result["images"]))}]
            for img_b64 in pdf_result["images"]:
                content_parts.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{img_b64}"},
                })
            llm_messages = [
                {"role": "system", "content": report_system_prompt},
                {"role": "user", "content": content_parts},
            ]
    else:
        # Image: send to vision model
        image_b64 = _read_image_as_base64(filename)
        if image_b64 is None:
            error_data = json.dumps(
                {"content": "报告图片文件不存在", "done": True, "message_id": None},
                ensure_ascii=False,
            )
            yield f"data: {error_data}\n\n"
            return
        mime_type = _get_image_mime_type(filename)
        vision_content = _build_vision_content("请分析这张医疗检验报告", image_b64, mime_type)
        llm_messages = [
            {"role": "system", "content": report_system_prompt},
            {"role": "user", "content": vision_content},
        ]
        use_vision = True

    llm_service, config_id = await get_llm_service(db)
    assistant_content = ""
    assistant_uid = str(uuid4())

    model_kwargs = {}
    if use_vision:
        model_kwargs["model"] = llm_service.vision_model or settings.LLM_VISION_MODEL

    try:
        async for chunk in llm_service.stream(llm_messages, **model_kwargs):
            assistant_content += chunk
            chunk_data = json.dumps(
                {"content": chunk, "done": False}, ensure_ascii=False
            )
            yield f"data: {chunk_data}\n\n"
    except Exception as e:
        await db.rollback()
        error_data = json.dumps(
            {"content": f"分析报告时出错: {str(e)}", "done": True, "message_id": None},
            ensure_ascii=False,
        )
        yield f"data: {error_data}\n\n"
        return

    assistant_msg = Message(
        message_uid=assistant_uid,
        session_id=session.id,
        user_id=user_id,
        role="assistant",
        content=assistant_content,
    )
    db.add(assistant_msg)
    session.message_count = (session.message_count or 0) + 1
    session.last_message_at = datetime.now(timezone.utc)
    await db.commit()

    usage = llm_service.get_last_usage()
    if usage:
        actual_model = model_kwargs.get("model", llm_service.model)
        await log_usage(db, config_id, user_id, session.id, actual_model, usage, "report_analysis")

    done_data = json.dumps(
        {"content": "", "done": True, "message_id": assistant_uid},
        ensure_ascii=False,
    )
    yield f"data: {done_data}\n\n"


async def chat_completion_stream(
    db: AsyncSession, user_id: int, session: Session, content: str
) -> AsyncGenerator[str, None]:

    user_msg = Message(
        message_uid=str(uuid4()),
        session_id=session.id,
        user_id=user_id,
        role="user",
        content=content,
    )
    db.add(user_msg)
    session.message_count = (session.message_count or 0) + 1
    session.last_message_at = datetime.now(timezone.utc)
    await db.flush()

    msg_stmt = (
        select(Message)
        .where(Message.session_id == session.id)
        .order_by(Message.created_at.desc())
        .limit(20)
    )
    msg_result = await db.execute(msg_stmt)
    recent_messages = list(reversed(list(msg_result.scalars().all())))

    # Build system prompt with user health profile
    profile_context = await _get_profile_context(db, user_id)
    system_prompt = SYSTEM_PROMPT + profile_context

    # Detect if any message contains a report_image, and build vision-compatible messages
    use_vision = False
    llm_messages = [{"role": "system", "content": system_prompt}]

    for msg in recent_messages:
        # Check if user message content is a report JSON (image or PDF)
        if msg.role == "user":
            try:
                msg_data = json.loads(msg.content)
                if isinstance(msg_data, dict) and msg_data.get("type") in ("report_image", "report_pdf", "chat_image"):
                    filename = msg_data["filename"]
                    if msg_data["type"] == "report_pdf":
                        # PDF: parse and include as text or page images
                        pdf_result = _parse_pdf(filename)
                        if pdf_result:
                            if pdf_result["mode"] == "text":
                                llm_messages.append({
                                    "role": "user",
                                    "content": f"以下是我的体检报告内容：\n\n{pdf_result['content']}",
                                })
                            else:
                                # Scanned PDF: include page images
                                use_vision = True
                                content_parts: list[dict] = [{"type": "text", "text": "以下是我的体检报告"}]
                                for img_b64 in pdf_result["images"]:
                                    content_parts.append({
                                        "type": "image_url",
                                        "image_url": {"url": f"data:image/png;base64,{img_b64}"},
                                    })
                                llm_messages.append({"role": "user", "content": content_parts})
                            continue
                    else:
                        # Image: build vision content
                        image_b64 = _read_image_as_base64(filename)
                        if image_b64:
                            use_vision = True
                            mime_type = _get_image_mime_type(filename)
                            img_text = "请分析这张医疗检验报告" if msg_data["type"] == "report_image" else "用户上传的图片"
                            vision_content = _build_vision_content(
                                img_text, image_b64, mime_type
                            )
                            llm_messages.append({"role": "user", "content": vision_content})
                            continue
            except (json.JSONDecodeError, KeyError, TypeError):
                pass
        llm_messages.append({"role": msg.role, "content": msg.content})

    llm_service, config_id = await get_llm_service(db)
    assistant_content = ""
    assistant_uid = str(uuid4())

    model_kwargs = {}
    if use_vision:
        model_kwargs["model"] = llm_service.vision_model or settings.LLM_VISION_MODEL

    try:
        async for chunk in llm_service.stream(llm_messages, **model_kwargs):
            assistant_content += chunk
            chunk_data = json.dumps(
                {"content": chunk, "done": False}, ensure_ascii=False
            )
            yield f"data: {chunk_data}\n\n"
    except Exception as e:
        await db.rollback()
        error_data = json.dumps(
            {"content": f"生成回答时出错: {str(e)}", "done": True, "message_id": None},
            ensure_ascii=False,
        )
        yield f"data: {error_data}\n\n"
        return

    assistant_msg = Message(
        message_uid=assistant_uid,
        session_id=session.id,
        user_id=user_id,
        role="assistant",
        content=assistant_content,
    )
    db.add(assistant_msg)
    session.message_count = (session.message_count or 0) + 1
    session.last_message_at = datetime.now(timezone.utc)

    if session.title == "新对话" and content:
        session.title = content[:50] + ("..." if len(content) > 50 else "")

    await db.commit()

    usage = llm_service.get_last_usage()
    if usage:
        actual_model = model_kwargs.get("model", llm_service.model)
        await log_usage(db, config_id, user_id, session.id, actual_model, usage, "chat")

    done_data = json.dumps(
        {"content": "", "done": True, "message_id": assistant_uid},
        ensure_ascii=False,
    )
    yield f"data: {done_data}\n\n"
