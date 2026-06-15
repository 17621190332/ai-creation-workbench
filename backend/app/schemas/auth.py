"""认证相关 Pydantic Schema（Pydantic v2）。"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """用户注册请求。"""

    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    display_name: Optional[str] = Field(None, max_length=100)

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    """用户登录请求。"""

    email: EmailStr
    password: str = Field(..., min_length=1)

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """认证令牌响应。"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"

    model_config = {"from_attributes": True}


class UserResponse(BaseModel):
    """用户信息响应。"""

    id: uuid.UUID
    username: str
    email: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}
