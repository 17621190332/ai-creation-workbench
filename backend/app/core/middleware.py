import time
import logging
from typing import Optional

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.config import settings

logger = logging.getLogger("app.middleware")


class LoggingMiddleware(BaseHTTPMiddleware):
    """记录每个请求的方法、路径、状态码和耗时。"""

    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.perf_counter()

        response = await call_next(request)

        elapsed = (time.perf_counter() - start_time) * 1000  # 毫秒
        logger.info(
            "%s %s -> %d (%.2fms)",
            request.method,
            request.url.path,
            response.status_code,
            elapsed,
        )

        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """基于Redis的滑动窗口限流中间件。

    默认禁用，通过配置 RATE_LIMIT_ENABLED=True 开启。
    """

    def __init__(self, app, redis_client=None):
        super().__init__(app)
        self._redis = redis_client

    async def dispatch(self, request: Request, call_next) -> Response:
        if not settings.RATE_LIMIT_ENABLED or self._redis is None:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        key = f"rate_limit:{client_ip}"

        try:
            current_time = time.time()
            window_start = current_time - settings.RATE_LIMIT_WINDOW

            async with self._redis.pipeline(transaction=True) as pipe:
                pipe.zremrangebyscore(key, 0, window_start)
                pipe.zcard(key)
                pipe.zadd(key, {str(current_time): current_time})
                pipe.expire(key, settings.RATE_LIMIT_WINDOW + 1)
                results = await pipe.execute()

            request_count = results[1]

            if request_count > settings.RATE_LIMIT_REQUESTS:
                from starlette.responses import JSONResponse
                return JSONResponse(
                    status_code=429,
                    content={"detail": "请求过于频繁，请稍后再试"},
                )
        except Exception:
            # Redis不可用时放行请求
            pass

        return await call_next(request)
