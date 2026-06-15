"""资产管理接口 — 上传、查询、详情、删除。"""

import uuid

from fastapi import APIRouter, Depends, Header, Query, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.asset import (
    AssetResponse,
    AssetUploadResponse,
)
from app.services.asset_service import AssetService
from app.core.exceptions import UnauthorizedException, BadRequestException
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


@router.get("", response_model=dict)
async def list_assets(
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    asset_type: str | None = Query(None, description="资产类型筛选"),
    search: str | None = Query(None, description="搜索关键词"),
):
    """获取资产列表 — 支持分页、类型筛选和搜索。"""
    assets, total = await AssetService.list_assets(
        db,
        user_id=user_id,
        page=page,
        page_size=page_size,
        asset_type=asset_type,
        search=search,
    )
    return {
        "items": assets,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("/upload", response_model=AssetUploadResponse, status_code=201)
async def upload_asset(
    file: UploadFile = File(...),
    asset_type: str = Form(...),
    project_id: uuid.UUID | None = Form(None),
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """上传资产文件 — 接收文件并创建资产记录。

    注意：当前为占位实现，文件存储到本地临时目录。
    生产环境应集成MinIO等对象存储。
    """
    import os
    import shutil

    if not file.filename:
        raise BadRequestException("文件名不能为空", "EMPTY_FILENAME")

    # 确定文件格式
    file_format = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else None

    # 保存到临时存储目录
    upload_dir = "/tmp/ai-creation-workbench/assets"
    os.makedirs(upload_dir, exist_ok=True)

    # 生成唯一文件名
    file_id = str(uuid.uuid4())
    storage_filename = f"{file_id}.{file_format}" if file_format else file_id
    storage_path = os.path.join(upload_dir, storage_filename)

    # 写入文件
    file_size = 0
    with open(storage_path, "wb") as f:
        while chunk := await file.read(1024 * 1024):  # 1MB chunks
            f.write(chunk)
            file_size += len(chunk)

    # 创建资产记录
    asset = await AssetService.upload_asset(
        db,
        user_id=user_id,
        name=file.filename,
        asset_type=asset_type,
        storage_path=storage_path,
        file_size_bytes=file_size,
        file_format=file_format,
        project_id=project_id,
    )

    return {
        "id": asset.id,
        "name": asset.name,
        "asset_type": asset.asset_type,
        "storage_path": asset.storage_path or storage_path,
        "file_size_bytes": asset.file_size_bytes or file_size,
        "file_format": asset.file_format or file_format or "unknown",
        "thumbnail_path": asset.thumbnail_path,
    }


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """获取资产详情。"""
    asset = await AssetService.get_asset(db, asset_id, user_id)
    return asset


@router.delete("/{asset_id}", status_code=204)
async def delete_asset(
    asset_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """删除资产。"""
    await AssetService.delete_asset(db, asset_id, user_id)
    return None
