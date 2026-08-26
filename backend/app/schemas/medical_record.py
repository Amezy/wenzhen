from datetime import date, datetime

from pydantic import BaseModel


class MedicalRecordBase(BaseModel):
    patient_name: str | None = None
    patient_gender: str | None = None
    patient_age: str | None = None
    card_no: str | None = None
    department: str | None = None
    visit_date: date | None = None
    chief_complaint: str | None = None
    present_illness: str | None = None
    past_history: str | None = None
    examination: str | None = None
    diagnosis: str | None = None
    treatment_plan: str | None = None
    disposal: str | None = None
    advice: str | None = None
    doctor_signature: str | None = None


class MedicalRecordCreate(MedicalRecordBase):
    patient_id: int


class MedicalRecordUpdate(MedicalRecordBase):
    pass


class MedicalRecordResponse(MedicalRecordBase):
    id: int
    patient_id: int
    doctor_id: int
    doctor_nickname: str | None = None
    patient_nickname: str | None = None
    created_at: datetime
    updated_at: datetime


class MedicalRecordListResponse(BaseModel):
    total: int
    items: list[MedicalRecordResponse]
