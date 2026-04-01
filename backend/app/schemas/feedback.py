from datetime import datetime

from pydantic import BaseModel


class FeedbackCreate(BaseModel):
    category: str = "other"
    content: str
    images: str | None = None


class FeedbackUpdate(BaseModel):
    status: str | None = None
    admin_reply: str | None = None


class FeedbackResponse(BaseModel):
    id: int
    user_id: int
    user_nickname: str | None = None
    category: str
    content: str
    images: str | None = None
    status: str
    admin_reply: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FeedbackListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[FeedbackResponse]
