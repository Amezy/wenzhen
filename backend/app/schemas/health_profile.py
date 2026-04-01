from datetime import date, datetime

from pydantic import BaseModel


class HealthProfileUpdate(BaseModel):
    height: float | None = None
    weight: float | None = None
    blood_type: str | None = None
    gender: str | None = None
    birth_date: date | None = None
    chronic_diseases: str | None = None
    allergies: str | None = None
    current_medications: str | None = None
    surgery_history: str | None = None
    medical_history: str | None = None
    recent_reports: str | None = None
    diet_habits: str | None = None
    exercise_frequency: str | None = None
    sleep_quality: str | None = None
    smoking: bool | None = None
    drinking: bool | None = None
    notes: str | None = None


class HealthProfileResponse(BaseModel):
    id: int
    user_id: int
    height: float | None = None
    weight: float | None = None
    bmi: float | None = None
    blood_type: str | None = None
    gender: str | None = None
    birth_date: date | None = None
    chronic_diseases: str | None = None
    allergies: str | None = None
    current_medications: str | None = None
    surgery_history: str | None = None
    medical_history: str | None = None
    recent_reports: str | None = None
    diet_habits: str | None = None
    exercise_frequency: str | None = None
    sleep_quality: str | None = None
    smoking: bool | None = None
    drinking: bool | None = None
    notes: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
