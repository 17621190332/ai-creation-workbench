"""游戏场景和构建相关 Pydantic Schema（Pydantic v2）。"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SceneCreate(BaseModel):
    """创建场景请求。"""

    name: str = Field(..., min_length=1, max_length=100)
    scene_type: str = Field(..., max_length=50)
    scene_data: dict = Field(default_factory=dict)
    script_content: Optional[str] = None
    order_index: int = Field(default=0)
    is_active: bool = Field(default=True)

    model_config = {"from_attributes": True}


class SceneUpdate(BaseModel):
    """更新场景请求。"""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    scene_type: Optional[str] = Field(None, max_length=50)
    scene_data: Optional[dict] = None
    script_content: Optional[str] = None
    order_index: Optional[int] = None
    is_active: Optional[bool] = None

    model_config = {"from_attributes": True}


class SceneResponse(BaseModel):
    """场景响应。"""

    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    scene_type: str
    scene_data: dict
    script_content: Optional[str] = None
    order_index: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BuildResponse(BaseModel):
    """构建记录响应。"""

    id: uuid.UUID
    project_id: uuid.UUID
    build_type: str
    status: str
    storage_path: Optional[str] = None
    file_size_bytes: Optional[int] = None
    godot_version: Optional[str] = None
    export_config: dict
    celery_task_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BuildLogResponse(BaseModel):
    """构建日志响应。"""

    id: uuid.UUID
    build_id: uuid.UUID
    build_log: Optional[str] = None
    status: str

    model_config = {"from_attributes": True}


class GameSettingsUpdate(BaseModel):
    """游戏设置更新请求。"""

    game_settings: dict = Field(..., description="游戏设置 JSON 配置")

    model_config = {"from_attributes": True}
