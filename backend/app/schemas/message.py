from datetime import datetime

from pydantic import BaseModel


class MessageResponse(BaseModel):
    id: int
    message_uid: str
    role: str
    content: str
    tokens_used: int | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[MessageResponse]
