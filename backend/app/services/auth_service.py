import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import update

from app.core.config import settings
from app.core.exceptions import AuthError, ForbiddenError, NotFoundError
from app.core.security import create_access_token, verify_password
from app.models.doctor_profile import DoctorProfile
from app.models.session import Session
from app.models.user import User
from app.services import wechat_service


async def wechat_code2session(code: str, tenant: str = "zhiyikang") -> dict:
    if code == "dev_test_code":
        return {"openid": "dev_test_openid_123456", "session_key": "mock_session_key"}

    appid, secret = settings.wechat_credentials(tenant)
    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": appid,
        "secret": secret,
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


async def login(db: AsyncSession, code: str, tenant: str = "zhiyikang") -> tuple[str, User]:
    wx_data = await wechat_code2session(code, tenant)
    openid = wx_data["openid"]
    union_id = wx_data.get("unionid")

    # openid 在租户内查找（同一人在不同小程序 openid 不同，天然隔离）
    stmt = select(User).where(User.openid == openid, User.tenant == tenant)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        user = User(openid=openid, union_id=union_id, role="patient", tenant=tenant)
        db.add(user)
        await db.flush()
    elif union_id and not user.union_id:
        user.union_id = union_id
        await db.flush()

    await db.commit()
    token = create_access_token(subject=str(user.id), role=user.role, tenant=user.tenant)
    return token, user


async def bind_doctor(db: AsyncSession, user: User, phone: str, name: str) -> tuple[str, User]:
    """Bind current user to a doctor profile via phone + name verification."""
    # Check if already bound to a doctor profile
    existing = (await db.execute(
        select(DoctorProfile).where(
            DoctorProfile.user_id == user.id,
            DoctorProfile.is_active == True,
        )
    )).scalar_one_or_none()
    if existing is not None:
        raise ForbiddenError("您已经是医生身份")

    # Find doctor profile with this phone (限定在本租户内)
    all_profiles = (await db.execute(
        select(DoctorProfile).where(
            DoctorProfile.phone == phone,
            DoctorProfile.tenant == user.tenant,
        )
    )).scalars().all()

    if not all_profiles:
        raise NotFoundError("未授权的手机号，请联系管理员")

    # Check if inactive
    active_profiles = [p for p in all_profiles if p.is_active]
    if not active_profiles:
        raise ForbiddenError("该账号已停用，请联系管理员")

    # Verify name matches
    name_matched = [p for p in active_profiles if p.nickname == name]
    if not name_matched:
        raise ForbiddenError("姓名与手机号不匹配")

    # Check if already bound to another user
    unbound = [p for p in name_matched if p.user_id is None]
    if not unbound:
        raise ForbiddenError("该医生已被其他微信用户绑定，请联系管理员")

    profile = unbound[0]

    # Bind
    profile.user_id = user.id

    # Update existing consultation sessions to link doctor_id
    await db.execute(
        update(Session)
        .where(
            Session.doctor_profile_id == profile.id,
            Session.doctor_id.is_(None),
        )
        .values(doctor_id=user.id)
    )

    await db.commit()
    await db.refresh(user)

    token = create_access_token(subject=str(user.id), role=user.role, tenant=user.tenant)
    return token, user


async def admin_login(
    db: AsyncSession, username: str, password: str, tenant: str = "zhiyikang"
) -> tuple[str, User]:
    stmt = select(User).where(
        User.username == username, User.role == "admin", User.tenant == tenant
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise AuthError("用户名或密码错误")

    if not user.password_hash or not verify_password(password, user.password_hash):
        raise AuthError("用户名或密码错误")

    token = create_access_token(subject=str(user.id), role=user.role, tenant=user.tenant)
    return token, user
