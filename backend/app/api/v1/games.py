"""游戏操作接口 — 场景CRUD和构建管理。"""

import uuid

from fastapi import APIRouter, Depends, Header, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.game import (
    SceneCreate,
    SceneUpdate,
    SceneResponse,
    BuildResponse,
)
from app.services.game_service import GameService
from app.core.exceptions import UnauthorizedException
from app.core.security import decode_access_token

router = APIRouter()


async def _get_current_user_id(authorization: str = Header(None)) -> uuid.UUID:
    """从请求头解析当前用户ID。"""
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

    return uuid.UUID(user_id_str)


# ---- 场景管理 ----

@router.get("/{project_id}/scenes", response_model=list[SceneResponse])
async def list_scenes(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """获取项目的场景列表。"""
    scenes = await GameService.get_scenes(db, project_id, user_id)
    return scenes


@router.post("/{project_id}/scenes", response_model=SceneResponse, status_code=201)
async def create_scene(
    project_id: uuid.UUID,
    data: SceneCreate,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """在项目中创建新场景。"""
    scene = await GameService.create_scene(
        db, project_id, user_id, data=data.model_dump()
    )
    return scene


@router.put("/{project_id}/scenes/{scene_id}", response_model=SceneResponse)
async def update_scene(
    project_id: uuid.UUID,
    scene_id: uuid.UUID,
    data: SceneUpdate,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """更新场景信息。"""
    scene = await GameService.update_scene(
        db, project_id, scene_id, user_id, data=data.model_dump(exclude_none=True)
    )
    return scene


@router.delete("/{project_id}/scenes/{scene_id}", status_code=204)
async def delete_scene(
    project_id: uuid.UUID,
    scene_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """删除场景。"""
    await GameService.delete_scene(db, project_id, scene_id, user_id)
    return None


# ---- 构建管理 ----

@router.post("/{project_id}/build", response_model=BuildResponse, status_code=201)
async def trigger_build(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
    build_type: str = Body("export", embed=True),
):
    """触发项目构建 — 创建构建记录并返回。"""
    build = await GameService.trigger_build(db, project_id, user_id, build_type)
    return build


@router.get("/{project_id}/build/{build_id}", response_model=BuildResponse)
async def get_build(
    project_id: uuid.UUID,
    build_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """查询构建状态。"""
    build = await GameService.get_build(db, project_id, build_id, user_id)
    return build
