"""认证接口 — 注册、登录、Token刷新、获取当前用户。"""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import AuthService
from app.core.exceptions import UnauthorizedException
from app.core.security import decode_access_token

router = APIRouter()


async def _get_user_id_from_token(authorization: str = Header(None)) -> str:
    """从请求头的 Authorization 中解析 user_id。"""
    if not authorization:
        raise UnauthorizedException("未提供认证凭证", "MISSING_TOKEN")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise UnauthorizedException("无效的认证格式", "INVALID_TOKEN_FORMAT")

    payload = decode_access_token(token)
    if payload is None:
        raise UnauthorizedException("无效的认证凭证", "INVALID_TOKEN")

    user_id = payload.get("sub")
    if user_id is None:
        raise UnauthorizedException("无效的认证凭证", "INVALID_TOKEN")

    return user_id


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户注册 — 验证用户名和邮箱唯一性后创建用户。"""
    user = await AuthService.register_user(
        db,
        username=data.username,
        email=data.email,
        password=data.password,
        display_name=data.display_name,
    )
    return user


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户登录 — 验证凭据并返回JWT令牌。"""
    user = await AuthService.authenticate_user(db, data.email, data.password)
    tokens = AuthService.create_tokens(str(user.id))
    return tokens


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    user_id: str = Depends(_get_user_id_from_token),
):
    """刷新Token — 使用当前有效的Token换取新的访问令牌。"""
    tokens = AuthService.create_tokens(user_id)
    return tokens


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    db: AsyncSession = Depends(get_db),
    user_id: str = Depends(_get_user_id_from_token),
):
    """获取当前用户信息 — 需要有效的JWT Token。"""
    user = await AuthService.get_user_by_id(db, user_id)
    return user
