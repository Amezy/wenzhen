import logging
import os
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import admin, ai_assist, article, auth, chat, consultation, doctor_portal, exam_record, exam_reminder, feedback, form_template, health_profile, medical_record, sessions, suggested_question, timeline
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.tenant import install_tenant_events

# 注册多租户全局读过滤 / 写标记事件
install_tenant_events()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="智益康问诊助手", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {duration:.3f}s")
    return response


app.include_router(auth.router)
app.include_router(sessions.router)
app.include_router(chat.router)
app.include_router(health_profile.router)
app.include_router(article.router)
app.include_router(admin.router)
app.include_router(doctor_portal.router)
app.include_router(consultation.router)
app.include_router(suggested_question.router)
app.include_router(feedback.router)
app.include_router(exam_reminder.router)
app.include_router(exam_record.router)
app.include_router(form_template.router)
app.include_router(medical_record.router)
app.include_router(timeline.router)
app.include_router(ai_assist.router)


os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
