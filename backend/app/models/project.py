"""项目模型。"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Project(BaseModel):
    """项目表模型。"""

    __tablename__ = "projects"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    game_type: Mapped[str] = mapped_column(String(20), nullable=False)
    game_genre: Mapped[Optional[str]] = mapped_column(String(50))
    thumbnail_url: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(20), default="draft", server_default="draft"
    )
    godot_version: Mapped[str] = mapped_column(
        String(20), default="4.4", server_default="4.4"
    )
    project_config: Mapped[dict] = mapped_column(
        JSONB, default=dict, server_default="{}"
    )
    game_settings: Mapped[dict] = mapped_column(
        JSONB, default=dict, server_default="{}"
    )
    total_scenes: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    total_assets: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    build_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    last_build_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # 关系
    user: Mapped["User"] = relationship("User", back_populates="projects")
    scenes: Mapped[list["Scene"]] = relationship(
        "Scene", back_populates="project", cascade="all, delete-orphan"
    )
    builds: Mapped[list["Build"]] = relationship(
        "Build", back_populates="project", cascade="all, delete-orphan"
    )
    assets: Mapped[list["Asset"]] = relationship(
        "Asset", back_populates="project"
    )
    generation_tasks: Mapped[list["GenerationTask"]] = relationship(
        "GenerationTask", back_populates="project"
    )
    conversations: Mapped[list["Conversation"]] = relationship(
        "Conversation", back_populates="project"
    )

    def __repr__(self) -> str:
        return f"<Project(id={self.id}, title={self.title!r})>"
