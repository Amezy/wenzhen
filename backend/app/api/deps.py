from typing import Optional

from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import AuthError, ForbiddenError
from app.core.security import verify_token
from app.models.doctor_profile import DoctorProfile
from app.models.user import User


async def get_current_tenant(
    x_tenant: Optional[str] = Header(None, alias="X-Tenant"),
    authorization: Optional[str] = Header(None),
) -> str:
    """解析当前请求所属租户。

    - 已登录：以 JWT 中的 tenant 为准（权威，防止伪造 X-Tenant 越权）。
    - 未登录（登录接口、公开列表）：使用 X-Tenant 请求头。
    - 兜底：默认租户。
    """
    if authorization and authorization.startswith("Bearer "):
        payload = verify_token(authorization[7:])
        if payload and payload.get("tenant"):
            return payload["tenant"]
    if x_tenant:
        return x_tenant
    return settings.DEFAULT_TENANT


async def get_current_user(
    authorization: Optional[str] = Header(None, description="Bearer token"),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization:
        raise AuthError("未提供认证信息")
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
    db: AsyncSession = Depends(get_db),
) -> User:
    stmt = select(DoctorProfile).where(
        DoctorProfile.user_id == current_user.id,
        DoctorProfile.is_active == True,
    )
    profile = (await db.execute(stmt)).scalar_one_or_none()
    if profile is None:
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
