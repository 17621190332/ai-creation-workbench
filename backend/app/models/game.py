"""场景和构建模型。"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Scene(BaseModel):
    """场景表模型。"""

    __tablename__ = "scenes"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    scene_type: Mapped[str] = mapped_column(String(50), nullable=False)
    scene_data: Mapped[dict] = mapped_column(
        JSONB, default=dict, server_default="{}"
    )
    script_content: Mapped[Optional[str]] = mapped_column(Text)
    order_index: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default="true"
    )

    # 关系
    project: Mapped["Project"] = relationship("Project", back_populates="scenes")

    def __repr__(self) -> str:
        return f"<Scene(id={self.id}, name={self.name!r}, project_id={self.project_id})>"


class Build(BaseModel):
    """构建表模型。"""

    __tablename__ = "builds"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    build_type: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    storage_path: Mapped[Optional[str]] = mapped_column(Text)
    file_size_bytes: Mapped[Optional[int]] = mapped_column(Integer)
    build_log: Mapped[Optional[str]] = mapped_column(Text)
    godot_version: Mapped[Optional[str]] = mapped_column(String(20))
    export_config: Mapped[dict] = mapped_column(
        JSONB, default=dict, server_default="{}"
    )
    celery_task_id: Mapped[Optional[str]] = mapped_column(String(255), index=True)

    # 关系
    project: Mapped["Project"] = relationship("Project", back_populates="builds")

    def __repr__(self) -> str:
        return f"<Build(id={self.id}, build_type={self.build_type!r}, status={self.status!r})>"
