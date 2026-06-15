"""项目相关 Pydantic Schema（Pydantic v2）。"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    """创建项目请求。"""

    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=5000)
    game_type: str = Field(..., max_length=20)
    game_genre: Optional[str] = Field(None, max_length=50)

    model_config = {"from_attributes": True}


class ProjectUpdate(BaseModel):
    """更新项目请求。"""

    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=5000)
    status: Optional[str] = Field(None, max_length=20)
    game_settings: Optional[dict] = None
    thumbnail_url: Optional[str] = None

    model_config = {"from_attributes": True}


class ProjectResponse(BaseModel):
    """项目响应。"""

    id: uuid.UUID
    title: str
    description: Optional[str] = None
    game_type: str
    game_genre: Optional[str] = None
    thumbnail_url: Optional[str] = None
    status: str
    total_scenes: int
    total_assets: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectListResponse(BaseModel):
    """项目列表响应。"""

    items: list[ProjectResponse]
    total: int
    page: int
    page_size: int

    model_config = {"from_attributes": True}
