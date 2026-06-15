"""认证业务逻辑。"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.exceptions import (
    ConflictException,
    NotFoundException,
    UnauthorizedException,
)
from app.models.user import User
from app.config import settings


class AuthService:
    """认证服务类，封装用户注册、登录、Token管理逻辑。"""

    @staticmethod
    async def register_user(
        db: AsyncSession,
        username: str,
        email: str,
        password: str,
        display_name: str | None = None,
    ) -> User:
        """注册新用户。

        Raises:
            ConflictException: 用户名或邮箱已存在
        """
        # 检查用户名唯一性
        result = await db.execute(select(User).where(User.username == username))
        if result.scalar_one_or_none() is not None:
            raise ConflictException("用户名已存在", "USERNAME_EXISTS")

        # 检查邮箱唯一性
        result = await db.execute(select(User).where(User.email == email))
        if result.scalar_one_or_none() is not None:
            raise ConflictException("邮箱已被注册", "EMAIL_EXISTS")

        user = User(
            username=username,
            email=email,
            password_hash=get_password_hash(password),
            display_name=display_name,
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user

    @staticmethod
    async def authenticate_user(
        db: AsyncSession, email: str, password: str
    ) -> User:
        """验证用户凭据。

        Raises:
            UnauthorizedException: 邮箱或密码错误
        """
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if user is None or not verify_password(password, user.password_hash):
            raise UnauthorizedException("邮箱或密码错误", "INVALID_CREDENTIALS")

        return user

    @staticmethod
    def create_tokens(user_id: str) -> dict:
        """为用户创建访问令牌和刷新令牌。

        Returns:
            dict: 包含 access_token, refresh_token, token_type
        """
        access_token = create_access_token(
            subject=user_id,
            expires_delta=None,  # 使用默认过期时间
        )
        refresh_token = create_access_token(
            subject=user_id,
            expires_delta=None,  # 后续可延长刷新令牌有效期
        )
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: str) -> User:
        """通过ID获取用户。

        Raises:
            NotFoundException: 用户不存在
        """
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user is None:
            raise NotFoundException("用户不存在", "USER_NOT_FOUND")
        return user
