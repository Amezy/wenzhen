from datetime import datetime, timezone

from sqlalchemy import delete as sa_delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.article import Article, ArticleLike
from app.models.user import User


def _escape_like(s: str) -> str:
    """Escape LIKE wildcard characters."""
    return s.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


async def get_articles(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    status: str | None = None,
    category: str | None = None,
    search: str | None = None,
    author_id: int | None = None,
    current_user_id: int | None = None,
) -> tuple[list[dict], int]:
    """List articles with optional filters."""
    filters = []
    if status:
        filters.append(Article.status == status)
    if category:
        filters.append(Article.category == category)
    if search:
        filters.append(Article.title.like(f"%{_escape_like(search)}%"))
    if author_id:
        filters.append(Article.author_id == author_id)

    total = (await db.execute(
        select(func.count()).select_from(Article).where(*filters)
    )).scalar() or 0

    # Build liked article IDs set for current user
    liked_ids: set[int] = set()
    if current_user_id:
        liked_stmt = select(ArticleLike.article_id).where(ArticleLike.user_id == current_user_id)
        liked_result = await db.execute(liked_stmt)
        liked_ids = {row[0] for row in liked_result.all()}

    stmt = (
        select(Article, User.nickname.label("author_nickname"))
        .outerjoin(User, Article.author_id == User.id)
        .where(*filters)
        .order_by(Article.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    rows = result.all()

    items = []
    for article, author_nickname in rows:
        items.append({
            "id": article.id,
            "title": article.title,
            "summary": article.summary,
            "content": article.content,
            "category": article.category,
            "cover_image_url": article.cover_image_url,
            "author_id": article.author_id,
            "author_nickname": author_nickname or "",
            "status": article.status,
            "view_count": article.view_count,
            "like_count": article.like_count,
            "is_liked": article.id in liked_ids,
            "created_at": article.created_at,
            "updated_at": article.updated_at,
        })
    return items, total


async def get_article_by_id(
    db: AsyncSession, article_id: int, current_user_id: int | None = None
) -> dict | None:
    """Get a single article with author nickname."""
    stmt = (
        select(Article, User.nickname.label("author_nickname"))
        .outerjoin(User, Article.author_id == User.id)
        .where(Article.id == article_id)
    )
    result = await db.execute(stmt)
    row = result.one_or_none()
    if row is None:
        return None

    article, author_nickname = row

    is_liked = False
    if current_user_id:
        like_row = await db.execute(
            select(ArticleLike.id).where(
                ArticleLike.article_id == article_id,
                ArticleLike.user_id == current_user_id,
            )
        )
        is_liked = like_row.scalar_one_or_none() is not None

    return {
        "id": article.id,
        "title": article.title,
        "summary": article.summary,
        "content": article.content,
        "category": article.category,
        "cover_image_url": article.cover_image_url,
        "author_id": article.author_id,
        "author_nickname": author_nickname or "",
        "status": article.status,
        "view_count": article.view_count,
        "like_count": article.like_count,
        "is_liked": is_liked,
        "created_at": article.created_at,
        "updated_at": article.updated_at,
    }


async def increment_view_count(db: AsyncSession, article_id: int) -> None:
    """Increment article view count by 1."""
    await db.execute(
        update(Article)
        .where(Article.id == article_id)
        .values(view_count=Article.view_count + 1)
    )
    await db.commit()


async def create_article(
    db: AsyncSession, author_id: int, data: "ArticleCreate", status: str = "draft"
) -> dict:
    """Create a new article."""
    article = Article(
        title=data.title,
        summary=data.summary,
        content=data.content,
        category=data.category,
        author_id=author_id,
        status=status,
    )
    db.add(article)
    await db.commit()
    await db.refresh(article)
    return await get_article_by_id(db, article.id)


async def update_article(db: AsyncSession, article_id: int, data: "ArticleUpdate") -> dict:
    """Update an existing article."""
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    if article is None:
        raise NotFoundError("文章不存在")

    # Whitelist allowed update fields
    allowed_fields = {"title", "summary", "content", "category", "cover_image_url"}
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if key in allowed_fields:
            # Validate cover_image_url is a relative path
            if key == "cover_image_url" and value and not value.startswith("/uploads/"):
                continue
            setattr(article, key, value)

    article.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return await get_article_by_id(db, article.id)


async def delete_article(db: AsyncSession, article_id: int) -> None:
    """Delete an article and its associated likes."""
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    if article is None:
        raise NotFoundError("文章不存在")

    # Delete associated likes first to avoid FK constraint violation
    await db.execute(sa_delete(ArticleLike).where(ArticleLike.article_id == article_id))
    await db.delete(article)
    await db.commit()


async def submit_for_review(db: AsyncSession, article_id: int, author_id: int) -> dict:
    """Submit an article for review (draft → pending). Verify ownership."""
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    if article is None:
        raise NotFoundError("文章不存在")
    if article.author_id != author_id:
        raise ForbiddenError("只能提交自己的文章")
    if article.status not in ("draft", "rejected"):
        raise ForbiddenError("只有草稿或被拒绝的文章可以提交审核")

    article.status = "pending"
    article.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return await get_article_by_id(db, article.id)


async def approve_article(db: AsyncSession, article_id: int) -> dict:
    """Approve an article (pending → published)."""
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    if article is None:
        raise NotFoundError("文章不存在")
    if article.status != "pending":
        raise ForbiddenError("只有待审核的文章可以通过")

    article.status = "published"
    article.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return await get_article_by_id(db, article.id)


async def reject_article(db: AsyncSession, article_id: int) -> dict:
    """Reject an article (pending → rejected)."""
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    if article is None:
        raise NotFoundError("文章不存在")
    if article.status != "pending":
        raise ForbiddenError("只有待审核的文章可以拒绝")

    article.status = "rejected"
    article.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return await get_article_by_id(db, article.id)


async def publish_article(db: AsyncSession, article_id: int) -> dict:
    """Publish an article (any status → published)."""
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    if article is None:
        raise NotFoundError("文章不存在")
    article.status = "published"
    article.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return await get_article_by_id(db, article.id)


async def unpublish_article(db: AsyncSession, article_id: int) -> dict:
    """Unpublish / take down an article (any status → draft)."""
    stmt = select(Article).where(Article.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    if article is None:
        raise NotFoundError("文章不存在")
    article.status = "draft"
    article.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return await get_article_by_id(db, article.id)


async def toggle_like(db: AsyncSession, article_id: int, user_id: int) -> dict:
    """Toggle like on an article. Returns {liked: bool, like_count: int}."""
    # Verify article exists
    article = (await db.execute(
        select(Article).where(Article.id == article_id)
    )).scalar_one_or_none()
    if article is None:
        raise NotFoundError("文章不存在")

    # Check existing like
    existing = (await db.execute(
        select(ArticleLike).where(
            ArticleLike.article_id == article_id,
            ArticleLike.user_id == user_id,
        )
    )).scalar_one_or_none()

    if existing:
        await db.execute(
            sa_delete(ArticleLike).where(ArticleLike.id == existing.id)
        )
        # Use func.greatest to prevent like_count going negative
        await db.execute(
            update(Article)
            .where(Article.id == article_id)
            .values(like_count=func.greatest(Article.like_count - 1, 0))
        )
        await db.commit()
        await db.refresh(article)
        return {"liked": False, "like_count": max(article.like_count, 0)}
    else:
        try:
            db.add(ArticleLike(article_id=article_id, user_id=user_id))
            await db.flush()
        except IntegrityError:
            # Concurrent duplicate like - already liked, treat as no-op
            await db.rollback()
            await db.refresh(article)
            return {"liked": True, "like_count": article.like_count}
        await db.execute(
            update(Article)
            .where(Article.id == article_id)
            .values(like_count=Article.like_count + 1)
        )
        await db.commit()
        await db.refresh(article)
        return {"liked": True, "like_count": article.like_count}
