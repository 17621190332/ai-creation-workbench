"""公共依赖注入 — 提供数据库会话、当前用户等依赖。"""

import uuid

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import decode_access_token
from app.core.exceptions import UnauthorizedException


async def get_current_user(
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_db),
):
    """从JWT Token中解析当前用户。

    解析成功后通过 AuthService 查询数据库中的完整用户信息。
    由于需要避免循环导入，这里返回 user_id，由路由层自行查询。

    Raises:
        UnauthorizedException: 认证凭证无效或缺失
    """
    if not authorization:
        raise UnauthorizedException("未提供认证凭证", "MISSING_TOKEN")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise UnauthorizedException("无效的认证格式", "INVALID_TOKEN_FORMAT")

    payload = decode_access_token(token)
    if payload is None:
        raise UnauthorizedException("无效的认证凭证", "INVALID_TOKEN")

    user_id_str = payload.get("sub")
    if user_id_str is None:
        raise UnauthorizedException("无效的认证凭证", "INVALID_TOKEN")

    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise UnauthorizedException("无效的用户标识", "INVALID_USER_ID")

    return {"user_id": user_id}
