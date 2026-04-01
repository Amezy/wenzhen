import time

import httpx

from app.core.config import settings
from app.core.exceptions import AuthError

# In-memory cache for access_token
_token_cache = {"token": "", "expires_at": 0}


async def get_access_token() -> str:
    """Get WeChat API access token, cached for 2 hours."""
    now = time.time()
    if _token_cache["token"] and _token_cache["expires_at"] > now:
        return _token_cache["token"]

    url = "https://api.weixin.qq.com/cgi-bin/token"
    params = {
        "grant_type": "client_credential",
        "appid": settings.WECHAT_APP_ID,
        "secret": settings.WECHAT_APP_SECRET,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()

    if "access_token" not in data:
        raise AuthError(f"获取access_token失败: {data.get('errmsg', '未知错误')}")

    _token_cache["token"] = data["access_token"]
    _token_cache["expires_at"] = now + data.get("expires_in", 7200) - 300  # 5min buffer
    return data["access_token"]


async def get_phone_number(phone_code: str) -> str:
    """Decode phone number from WeChat getPhoneNumber code."""
    # Dev mode shortcut
    if phone_code == "dev_test_phone_code":
        return "13800000000"

    access_token = await get_access_token()
    url = f"https://api.weixin.qq.com/wxa/business/getuserphonenumber?access_token={access_token}"
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, json={"code": phone_code})
        data = resp.json()

    if data.get("errcode", 0) != 0:
        raise AuthError(f"获取手机号失败: {data.get('errmsg', '未知错误')}")

    phone_info = data.get("phone_info", {})
    phone = phone_info.get("purePhoneNumber") or phone_info.get("phoneNumber")
    if not phone:
        raise AuthError("获取手机号失败: 未解析到手机号")
    return phone
