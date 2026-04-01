from datetime import date, datetime

from pydantic import BaseModel


class DoctorProfileCreate(BaseModel):
    phone: str
    nickname: str | None = None
    gender: str | None = None
    birth_date: date | None = None
    id_card: str | None = None
    title: str | None = None
    specialty: str | None = None
    hospital: str | None = None
    department: str | None = None
    introduction: str | None = None


class DoctorProfileUpdate(BaseModel):
    nickname: str | None = None
    gender: str | None = None
    birth_date: date | None = None
    id_card: str | None = None
    title: str | None = None
    specialty: str | None = None
    hospital: str | None = None
    department: str | None = None
    introduction: str | None = None
    is_active: bool | None = None
    phone: str | None = None


class DoctorProfileResponse(BaseModel):
    id: int
    user_id: int | None = None
    nickname: str
    avatar_url: str | None = None
    phone: str | None = None
    gender: str | None = None
    birth_date: date | None = None
    id_card: str | None = None
    is_bound: bool = False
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
