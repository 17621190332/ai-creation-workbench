"""AI 生成和对话相关 Pydantic Schema（Pydantic v2）。"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AIGenerateRequest(BaseModel):
    """AI 生成请求。"""

    prompt: str = Field(..., min_length=1, description="生成提示词")
    model_type: str = Field(..., description="AI 模型类型")
    params: Optional[dict] = Field(default_factory=dict, description="生成参数")

    model_config = {"from_attributes": True}


class AIChatRequest(BaseModel):
    """AI 对话请求。"""

    message: str = Field(..., min_length=1, description="用户消息")
    conversation_id: Optional[uuid.UUID] = Field(None, description="对话 ID（新对话可不传）")
    project_id: Optional[uuid.UUID] = Field(None, description="关联项目 ID")

    model_config = {"from_attributes": True}


class AIChatResponse(BaseModel):
    """AI 对话响应。"""

    conversation_id: uuid.UUID
    message_id: uuid.UUID
    role: str
    content: str
    content_type: str
    tokens_count: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class GenerationTaskResponse(BaseModel):
    """AI 生成任务响应。"""

    id: uuid.UUID
    user_id: uuid.UUID
    project_id: Optional[uuid.UUID] = None
    task_type: str
    status: str
    input_params: dict
    output_result: dict
    progress: float
    error_message: Optional[str] = None
    celery_task_id: Optional[str] = None
    ai_model_used: Optional[str] = None
    tokens_used: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
