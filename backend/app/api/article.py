from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.models.user import User
from app.schemas.article import ArticleListResponse, ArticleResponse, LikeResponse
from app.services import article_service

router = APIRouter(prefix="/api/articles", tags=["articles"])

ARTICLE_CATEGORIES = ["慢病管理", "健康饮食", "运动康复", "心理健康", "用药指导", "健康科普"]


@router.get("", response_model=ArticleListResponse)
async def list_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: str | None = Query(None),
    search: str | None = Query(None, max_length=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List published articles for patients."""
    items, total = await article_service.get_articles(
        db, page=page, page_size=page_size, status="published",
        category=category, search=search, current_user_id=user.id,
    )
    return ArticleListResponse(
        total=total, page=page, page_size=page_size,
        items=[ArticleResponse(**item) for item in items],
    )


@router.get("/categories")
async def get_categories():
    """Return fixed category list."""
    return ARTICLE_CATEGORIES


@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(
    article_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get article detail and increment view count."""
    article = await article_service.get_article_by_id(db, article_id, current_user_id=user.id)
    if article is None or article["status"] != "published":
        raise NotFoundError("文章不存在")
    await article_service.increment_view_count(db, article_id)
    article["view_count"] += 1
    return ArticleResponse(**article)


@router.post("/{article_id}/like", response_model=LikeResponse)
async def toggle_like(
    article_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Toggle like on an article."""
    return await article_service.toggle_like(db, article_id, user.id)
