from datetime import datetime

from pydantic import BaseModel


class SuggestedQuestionCreate(BaseModel):
    content: str
    is_active: bool = True
    sort_order: int = 0


class SuggestedQuestionUpdate(BaseModel):
    content: str | None = None
    is_active: bool | None = None
    sort_order: int | None = None


class SuggestedQuestionResponse(BaseModel):
    id: int
    content: str
    is_active: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SuggestedQuestionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[SuggestedQuestionResponse]


class AIGenerateRequest(BaseModel):
    count: int = 5
