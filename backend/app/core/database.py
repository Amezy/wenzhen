from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False, pool_pre_ping=True)

async_session_factory = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def get_db(request: Request):
    # 解析当前请求租户并绑定到 session，供多租户全局读过滤/写标记事件使用
    from app.core.tenant import resolve_tenant

    tenant = resolve_tenant(
        request.headers.get("authorization"),
        request.headers.get("x-tenant"),
    )
    async with async_session_factory() as session:
        session.info["tenant"] = tenant
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
