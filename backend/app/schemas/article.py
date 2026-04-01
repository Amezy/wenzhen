from datetime import datetime

from pydantic import BaseModel


class ArticleCreate(BaseModel):
    title: str
    summary: str | None = None
    content: str
    category: str = "健康科普"


class ArticleUpdate(BaseModel):
    title: str | None = None
    summary: str | None = None
    content: str | None = None
    category: str | None = None
    cover_image_url: str | None = None


class ArticleResponse(BaseModel):
    id: int
    title: str
    summary: str | None = None
    content: str
    category: str
    cover_image_url: str | None = None
    author_id: int
    author_nickname: str | None = None
    status: str
    view_count: int
    like_count: int = 0
    is_liked: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LikeResponse(BaseModel):
    liked: bool
    like_count: int


class ArticleListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[ArticleResponse]
