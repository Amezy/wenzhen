from datetime import datetime

from pydantic import BaseModel


class DoctorProfileCreate(BaseModel):
    user_id: int
    title: str | None = None
    specialty: str | None = None
    hospital: str | None = None
    department: str | None = None
    introduction: str | None = None


class DoctorProfileUpdate(BaseModel):
    title: str | None = None
    specialty: str | None = None
    hospital: str | None = None
    department: str | None = None
    introduction: str | None = None


class DoctorProfileResponse(BaseModel):
    id: int
    user_id: int
    nickname: str
    avatar_url: str | None = None
    title: str | None = None
    specialty: str | None = None
    hospital: str | None = None
    department: str | None = None
    introduction: str | None = None
    is_active: bool = True
    created_at: datetime

    model_config = {"from_attributes": True}


class DoctorListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[DoctorProfileResponse]
