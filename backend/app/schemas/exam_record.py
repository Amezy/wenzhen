from datetime import date, datetime
from typing import Any

from pydantic import BaseModel


class ExamRecordCreate(BaseModel):
    patient_id: int
    exam_name: str
    exam_date: date | None = None
    result_summary: str | None = None
    template_id: int | None = None
    form_data: dict[str, Any] | list[Any] | None = None
    attachments: list[str] | None = None


class ExamRecordUpdate(BaseModel):
    exam_name: str | None = None
    exam_date: date | None = None
    result_summary: str | None = None
    form_data: dict[str, Any] | list[Any] | None = None
    attachments: list[str] | None = None


class ExamRecordResponse(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    exam_name: str
    exam_date: date | None = None
    result_summary: str | None = None
    template_id: int | None = None
    form_data: Any | None = None
    attachments: list[str] | None = None
    patient_nickname: str | None = None
    doctor_nickname: str | None = None
    created_at: datetime


class ExamRecordListResponse(BaseModel):
    total: int
    items: list[ExamRecordResponse]
