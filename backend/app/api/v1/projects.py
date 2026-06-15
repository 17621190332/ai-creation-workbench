"""项目CRUD接口。"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectListResponse,
)
from app.services.project_service import ProjectService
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


@router.get("", response_model=ProjectListResponse)
async def list_projects(
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: str | None = Query(None, description="搜索关键词"),
    status: str | None = Query(None, description="项目状态筛选"),
):
    """获取项目列表 — 支持分页、搜索和状态筛选。"""
    projects, total = await ProjectService.get_user_projects(
        db,
        user_id=user_id,
        page=page,
        page_size=page_size,
        search=search,
        status=status,
    )
    return {
        "items": projects,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("", response_model=ProjectResponse, status_code=201)
async def create_project(
    data: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """创建新项目。"""
    project = await ProjectService.create_project(
        db, user_id=user_id, data=data.model_dump()
    )
    return project


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """获取项目详情。"""
    project = await ProjectService.get_project(db, project_id, user_id)
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: uuid.UUID,
    data: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """更新项目信息。"""
    project = await ProjectService.update_project(
        db, project_id, user_id, data=data.model_dump(exclude_none=True)
    )
    return project


@router.delete("/{project_id}", status_code=204)
async def delete_project(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """删除项目。"""
    await ProjectService.delete_project(db, project_id, user_id)
    return None
