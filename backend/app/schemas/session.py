from datetime import datetime

from pydantic import BaseModel


class SessionCreate(BaseModel):
    title: str | None = None


class SessionResponse(BaseModel):
    id: int
    session_uid: str
    title: str
    message_count: int
    last_message_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ConsultationSessionResponse(BaseModel):
    id: int
    session_uid: str
    title: str
    message_count: int
    last_message_at: datetime | None = None
    last_message: str | None = None
    created_at: datetime
    doctor_nickname: str = ""
    doctor_avatar: str | None = None
    doctor_specialty: str | None = None


class SessionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[SessionResponse]


class ConsultationSessionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[ConsultationSessionResponse]


class DoctorConsultationSessionResponse(BaseModel):
    id: int
    session_uid: str
    title: str
    message_count: int
    last_message_at: datetime | None = None
    last_message: str | None = None
    created_at: datetime
    patient_id: int | None = None
    patient_nickname: str = ""
    patient_avatar: str | None = None
    has_unread: bool = False


class DoctorConsultationSessionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[DoctorConsultationSessionResponse]
