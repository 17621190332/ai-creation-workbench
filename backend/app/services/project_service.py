"""项目业务逻辑。"""

import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException, ForbiddenException
from app.models.project import Project


class ProjectService:
    """项目服务类，封装项目CRUD操作。"""

    @staticmethod
    async def create_project(
        db: AsyncSession, user_id: uuid.UUID, data: dict
    ) -> Project:
        """创建新项目。"""
        project = Project(user_id=user_id, **data)
        db.add(project)
        await db.flush()
        await db.refresh(project)
        return project

    @staticmethod
    async def get_user_projects(
        db: AsyncSession,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[Project], int]:
        """获取用户项目列表（分页、筛选、搜索）。

        Returns:
            tuple: (项目列表, 总数)
        """
        query = select(Project).where(Project.user_id == user_id)

        if status:
            query = query.where(Project.status == status)
        if search:
            query = query.where(Project.title.ilike(f"%{search}%"))

        # 获取总数
        count_query = select(func.count()).select_from(query.subquery())
        result = await db.execute(count_query)
        total = result.scalar() or 0

        # 分页查询
        offset = (page - 1) * page_size
        query = query.order_by(Project.updated_at.desc()).offset(offset).limit(page_size)
        result = await db.execute(query)
        projects = list(result.scalars().all())

        return projects, total

    @staticmethod
    async def get_project(
        db: AsyncSession, project_id: uuid.UUID, user_id: uuid.UUID | None = None
    ) -> Project:
        """获取项目详情。

        Raises:
            NotFoundException: 项目不存在
            ForbiddenException: 无权访问（如果提供了user_id）
        """
        result = await db.execute(select(Project).where(Project.id == project_id))
        project = result.scalar_one_or_none()

        if project is None:
            raise NotFoundException("项目不存在", "PROJECT_NOT_FOUND")

        if user_id is not None and project.user_id != user_id:
            raise ForbiddenException("无权访问该项目", "PROJECT_FORBIDDEN")

        return project

    @staticmethod
    async def update_project(
        db: AsyncSession, project_id: uuid.UUID, user_id: uuid.UUID, data: dict
    ) -> Project:
        """更新项目。

        Raises:
            NotFoundException: 项目不存在
            ForbiddenException: 无权修改
        """
        project = await ProjectService.get_project(db, project_id, user_id)

        for key, value in data.items():
            if value is not None:
                setattr(project, key, value)

        await db.flush()
        await db.refresh(project)
        return project

    @staticmethod
    async def delete_project(
        db: AsyncSession, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        """删除项目。

        Raises:
            NotFoundException: 项目不存在
            ForbiddenException: 无权删除
        """
        project = await ProjectService.get_project(db, project_id, user_id)
        await db.delete(project)
        await db.flush()
        return True
