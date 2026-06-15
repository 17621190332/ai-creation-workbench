"""资产相关 Pydantic Schema（Pydantic v2）。"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AssetResponse(BaseModel):
    """资产响应。"""

    id: uuid.UUID
    project_id: Optional[uuid.UUID] = None
    user_id: uuid.UUID
    name: str
    asset_type: str
    sub_type: Optional[str] = None
    file_format: Optional[str] = None
    file_size_bytes: Optional[int] = None
    storage_path: Optional[str] = None
    thumbnail_path: Optional[str] = None
    metadata: dict
    ai_prompt: Optional[str] = None
    ai_model: Optional[str] = None
    is_ai_generated: bool
    tags: list[str]
    usage_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AssetUploadResponse(BaseModel):
    """资产上传响应。"""

    id: uuid.UUID
    name: str
    asset_type: str
    storage_path: str
    file_size_bytes: int
    file_format: str
    thumbnail_path: Optional[str] = None

    model_config = {"from_attributes": True}


class AssetVariantRequest(BaseModel):
    """资产变体请求。"""

    prompt: str = Field(..., min_length=1, description="AI 生成变体的提示词")
    model_type: Optional[str] = Field(None, description="AI 模型类型")
    params: Optional[dict] = Field(default_factory=dict, description="生成参数")

    model_config = {"from_attributes": True}
