"""API v1 路由聚合。"""

from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.projects import router as projects_router
from app.api.v1.games import router as games_router
from app.api.v1.assets import router as assets_router
from app.api.v1.ai import router as ai_router
from app.api.v1.ws import router as ws_router

api_v1_router = APIRouter()

api_v1_router.include_router(auth_router, prefix="/auth", tags=["认证"])
api_v1_router.include_router(projects_router, prefix="/projects", tags=["项目"])
api_v1_router.include_router(games_router, prefix="/projects", tags=["游戏"])
api_v1_router.include_router(assets_router, prefix="/assets", tags=["资产"])
api_v1_router.include_router(ai_router, prefix="/ai", tags=["AI生成"])
api_v1_router.include_router(ws_router, prefix="/ws", tags=["WebSocket"])
