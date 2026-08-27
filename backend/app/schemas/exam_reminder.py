from datetime import datetime

from pydantic import BaseModel


class ExamReminderCreate(BaseModel):
    patient_id: int
    exam_name: str          # 复诊事由
    exam_info: str | None = None  # 复诊说明/备注
    remind_at: datetime     # 复诊提醒时间


class ExamReminderUpdate(BaseModel):
    exam_name: str | None = None
    exam_info: str | None = None
    remind_at: datetime | None = None
    status: str | None = None


class ExamReminderResponse(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    exam_name: str
    exam_info: str | None = None
    remind_at: datetime
    status: str
    is_due: bool = False
    patient_nickname: str | None = None
    doctor_nickname: str | None = None
    created_at: datetime


class ExamReminderListResponse(BaseModel):
    total: int
    items: list[ExamReminderResponse]
