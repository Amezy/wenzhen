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


class SessionListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[SessionResponse]
