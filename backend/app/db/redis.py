from typing import Optional

import redis.asyncio as aioredis

from app.config import settings

redis_client: Optional[aioredis.Redis] = None


async def init_redis() -> None:
    """初始化Redis连接。"""
    global redis_client
    redis_client = aioredis.from_url(
        settings.REDIS_URL,
        password=settings.REDIS_PASSWORD,
        encoding="utf-8",
        decode_responses=True,
    )
    await redis_client.ping()


async def close_redis() -> None:
    """关闭Redis连接。"""
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


def get_redis() -> aioredis.Redis:
    """获取Redis客户端实例。"""
    if redis_client is None:
        raise RuntimeError("Redis客户端尚未初始化")
    return redis_client
