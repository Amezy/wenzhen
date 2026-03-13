from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import AuthError, ForbiddenError
from app.core.security import verify_token
from app.models.user import User


async def get_current_user(
    authorization: str = Header(..., description="Bearer token"),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization.startswith("Bearer "):
        raise AuthError("无效的认证头")

    token = authorization[7:]
    payload = verify_token(token)
    if payload is None:
        raise AuthError("Token无效或已过期")

    user_id = payload.get("sub")
    if user_id is None:
        raise AuthError("Token无效")

    try:
        uid = int(user_id)
    except (ValueError, TypeError):
        raise AuthError("Token无效")
    stmt = select(User).where(User.id == uid)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None:
        raise AuthError("用户不存在")

    return user


async def require_doctor(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != "doctor":
        raise ForbiddenError("仅医生可访问")
    return current_user


async def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != "admin":
        raise ForbiddenError("仅管理员可访问")
    return current_user


async def require_super_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != "admin" or not current_user.is_super_admin:
        raise ForbiddenError("仅超级管理员可访问")
    return current_user
