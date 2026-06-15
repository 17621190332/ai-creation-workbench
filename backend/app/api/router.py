"""主路由聚合 — 注册各版本 API 路由。"""

from fastapi import APIRouter

from app.api.v1 import api_v1_router

api_router = APIRouter()
api_router.include_router(api_v1_router)
