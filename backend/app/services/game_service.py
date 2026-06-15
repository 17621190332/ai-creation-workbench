"""游戏业务逻辑（场景CRUD和构建管理）。"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException, ForbiddenException
from app.models.game import Scene, Build
from app.models.project import Project


class GameService:
    """游戏服务类，封装场景管理和构建触发逻辑。"""

    @staticmethod
    async def _verify_project_ownership(
        db: AsyncSession, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> Project:
        """验证项目归属权。"""
        result = await db.execute(select(Project).where(Project.id == project_id))
        project = result.scalar_one_or_none()
        if project is None:
            raise NotFoundException("项目不存在", "PROJECT_NOT_FOUND")
        if project.user_id != user_id:
            raise ForbiddenException("无权操作该项目", "PROJECT_FORBIDDEN")
        return project

    # ---- 场景管理 ----

    @staticmethod
    async def get_scenes(
        db: AsyncSession, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[Scene]:
        """获取项目场景列表。"""
        await GameService._verify_project_ownership(db, project_id, user_id)

        result = await db.execute(
            select(Scene)
            .where(Scene.project_id == project_id)
            .order_by(Scene.order_index.asc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def create_scene(
        db: AsyncSession, project_id: uuid.UUID, user_id: uuid.UUID, data: dict
    ) -> Scene:
        """创建新场景。"""
        await GameService._verify_project_ownership(db, project_id, user_id)

        scene = Scene(project_id=project_id, **data)
        db.add(scene)
        await db.flush()
        await db.refresh(scene)
        return scene

    @staticmethod
    async def update_scene(
        db: AsyncSession,
        project_id: uuid.UUID,
        scene_id: uuid.UUID,
        user_id: uuid.UUID,
        data: dict,
    ) -> Scene:
        """更新场景。"""
        await GameService._verify_project_ownership(db, project_id, user_id)

        result = await db.execute(
            select(Scene).where(
                Scene.id == scene_id, Scene.project_id == project_id
            )
        )
        scene = result.scalar_one_or_none()
        if scene is None:
            raise NotFoundException("场景不存在", "SCENE_NOT_FOUND")

        for key, value in data.items():
            if value is not None:
                setattr(scene, key, value)

        await db.flush()
        await db.refresh(scene)
        return scene

    @staticmethod
    async def delete_scene(
        db: AsyncSession,
        project_id: uuid.UUID,
        scene_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> bool:
        """删除场景。"""
        await GameService._verify_project_ownership(db, project_id, user_id)

        result = await db.execute(
            select(Scene).where(
                Scene.id == scene_id, Scene.project_id == project_id
            )
        )
        scene = result.scalar_one_or_none()
        if scene is None:
            raise NotFoundException("场景不存在", "SCENE_NOT_FOUND")

        await db.delete(scene)
        await db.flush()
        return True

    # ---- 构建管理 ----

    @staticmethod
    async def trigger_build(
        db: AsyncSession,
        project_id: uuid.UUID,
        user_id: uuid.UUID,
        build_type: str,
    ) -> Build:
        """触发项目构建。

        创建一条状态为 pending 的构建记录，后续由 Celery 任务处理。
        """
        await GameService._verify_project_ownership(db, project_id, user_id)

        build = Build(
            project_id=project_id,
            build_type=build_type,
            status="pending",
        )
        db.add(build)
        await db.flush()
        await db.refresh(build)
        return build

    @staticmethod
    async def get_build(
        db: AsyncSession,
        project_id: uuid.UUID,
        build_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Build:
        """获取构建状态。"""
        await GameService._verify_project_ownership(db, project_id, user_id)

        result = await db.execute(
            select(Build).where(
                Build.id == build_id, Build.project_id == project_id
            )
        )
        build = result.scalar_one_or_none()
        if build is None:
            raise NotFoundException("构建记录不存在", "BUILD_NOT_FOUND")
        return build
