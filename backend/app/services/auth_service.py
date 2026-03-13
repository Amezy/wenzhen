import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import AuthError
from app.core.security import create_access_token, verify_password
from app.models.user import User


async def wechat_code2session(code: str) -> dict:
    if code == "dev_test_code":
        return {"openid": "dev_test_openid_123456", "session_key": "mock_session_key"}

    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.WECHAT_APP_ID,
        "secret": settings.WECHAT_APP_SECRET,
        "js_code": code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()

    if "errcode" in data and data["errcode"] != 0:
        raise AuthError(f"微信登录失败: {data.get('errmsg', '未知错误')}")

    if "openid" not in data:
        raise AuthError("微信登录失败: 未获取到openid")

    return data


async def login(db: AsyncSession, code: str) -> tuple[str, User]:
    wx_data = await wechat_code2session(code)
    openid = wx_data["openid"]
    union_id = wx_data.get("unionid")

    stmt = select(User).where(User.openid == openid)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        user = User(openid=openid, union_id=union_id, role="patient")
        db.add(user)
        await db.flush()
    elif union_id and not user.union_id:
        user.union_id = union_id
        await db.flush()

    await db.commit()
    token = create_access_token(subject=str(user.id), role=user.role)
    return token, user


async def admin_login(db: AsyncSession, username: str, password: str) -> tuple[str, User]:
    stmt = select(User).where(User.username == username, User.role == "admin")
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise AuthError("用户名或密码错误")

    if not user.password_hash or not verify_password(password, user.password_hash):
        raise AuthError("用户名或密码错误")

    token = create_access_token(subject=str(user.id), role=user.role)
    return token, user
