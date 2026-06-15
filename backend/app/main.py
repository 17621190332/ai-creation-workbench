from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.router import api_router
from app.core.middleware import LoggingMiddleware
from app.core.exceptions import (
    UnauthorizedException,
    ForbiddenException,
    NotFoundException,
    InternalServerException,
)

app = FastAPI(
    title="AI创作工作台",
    description="AI创作工作台后端API服务",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS中间件 — 开发阶段允许所有来源
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 日志中间件
app.add_middleware(LoggingMiddleware)

# 注册路由
app.include_router(api_router, prefix="/api/v1")


# ---- 异常处理器 ----

@app.exception_handler(UnauthorizedException)
async def unauthorized_exception_handler(request, exc: UnauthorizedException):
    return JSONResponse(
        status_code=401,
        content={"detail": exc.detail, "code": exc.code},
    )


@app.exception_handler(ForbiddenException)
async def forbidden_exception_handler(request, exc: ForbiddenException):
    return JSONResponse(
        status_code=403,
        content={"detail": exc.detail, "code": exc.code},
    )


@app.exception_handler(NotFoundException)
async def not_found_exception_handler(request, exc: NotFoundException):
    return JSONResponse(
        status_code=404,
        content={"detail": exc.detail, "code": exc.code},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "detail": "请求参数验证失败",
            "errors": exc.errors(),
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误"},
    )


# ---- 健康检查 ----

@app.get("/health")
async def health_check():
    return {"status": "ok"}
