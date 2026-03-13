from datetime import datetime

from pydantic import BaseModel


class LoginRequest(BaseModel):
    code: str


class AdminLoginRequest(BaseModel):
    username: str
    password: str


class UserProfile(BaseModel):
    id: int
    openid: str | None = None
    nickname: str
    avatar_url: str | None = None
    role: str = "patient"
    is_super_admin: bool = False
    phone: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class UpdateProfileRequest(BaseModel):
    nickname: str | None = None
    avatar_url: str | None = None


class LoginResponse(BaseModel):
    token: str
    user: UserProfile
