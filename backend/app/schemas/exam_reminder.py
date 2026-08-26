from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ExamReminderCreate(BaseModel):
    patient_id: int
    exam_name: str
    exam_info: str | None = None
    remind_at: datetime
    template_id: int | None = None
    form_data: dict[str, Any] | list[Any] | None = None
    attachments: list[str] | None = None


class ExamReminderUpdate(BaseModel):
    exam_name: str | None = None
    exam_info: str | None = None
    remind_at: datetime | None = None
    status: str | None = None
    form_data: dict[str, Any] | list[Any] | None = None
    attachments: list[str] | None = None


class ExamReminderResponse(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    exam_name: str
    exam_info: str | None = None
    remind_at: datetime
    status: str
    is_due: bool = False
    template_id: int | None = None
    form_data: Any | None = None
    attachments: list[str] | None = None
    patient_nickname: str | None = None
    doctor_nickname: str | None = None
    created_at: datetime


class ExamReminderListResponse(BaseModel):
    total: int
    items: list[ExamReminderResponse]
