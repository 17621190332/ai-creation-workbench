"""资产业务逻辑。"""

import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.asset import Asset


class AssetService:
    """资产服务类，封装资产上传、查询、删除操作。"""

    @staticmethod
    async def upload_asset(
        db: AsyncSession,
        user_id: uuid.UUID,
        name: str,
        asset_type: str,
        storage_path: str,
        file_size_bytes: int,
        file_format: str | None = None,
        metadata: dict | None = None,
        project_id: uuid.UUID | None = None,
    ) -> Asset:
        """创建资产记录（文件已由路由层处理上传后调用）。"""
        asset = Asset(
            user_id=user_id,
            project_id=project_id,
            name=name,
            asset_type=asset_type,
            file_format=file_format,
            file_size_bytes=file_size_bytes,
            storage_path=storage_path,
            metadata=metadata or {},
        )
        db.add(asset)
        await db.flush()
        await db.refresh(asset)
        return asset

    @staticmethod
    async def list_assets(
        db: AsyncSession,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 20,
        asset_type: str | None = None,
        search: str | None = None,
    ) -> tuple[list[Asset], int]:
        """获取用户资产列表（分页、筛选）。

        Returns:
            tuple: (资产列表, 总数)
        """
        query = select(Asset).where(Asset.user_id == user_id)

        if asset_type:
            query = query.where(Asset.asset_type == asset_type)
        if search:
            query = query.where(Asset.name.ilike(f"%{search}%"))

        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        result = await db.execute(count_query)
        total = result.scalar() or 0

        # 分页查询
        offset = (page - 1) * page_size
        query = query.order_by(Asset.created_at.desc()).offset(offset).limit(page_size)
        result = await db.execute(query)
        assets = list(result.scalars().all())

        return assets, total

    @staticmethod
    async def get_asset(
        db: AsyncSession, asset_id: uuid.UUID, user_id: uuid.UUID
    ) -> Asset:
        """获取资产详情。

        Raises:
            NotFoundException: 资产不存在
        """
        result = await db.execute(
            select(Asset).where(Asset.id == asset_id, Asset.user_id == user_id)
        )
        asset = result.scalar_one_or_none()
        if asset is None:
            raise NotFoundException("资产不存在", "ASSET_NOT_FOUND")
        return asset

    @staticmethod
    async def delete_asset(
        db: AsyncSession, asset_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        """删除资产。

        Raises:
            NotFoundException: 资产不存在
        """
        asset = await AssetService.get_asset(db, asset_id, user_id)
        await db.delete(asset)
        await db.flush()
        return True
