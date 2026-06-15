"""AI生成接口 — 对话（SSE流式）、生成任务和任务状态查询。"""

import uuid
import json

from fastapi import APIRouter, Depends, Header, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.ai import (
    AIChatRequest,
    AIChatResponse,
    AIGenerateRequest,
    GenerationTaskResponse,
)
from app.services.ai_service import AIService
from app.core.exceptions import UnauthorizedException, NotFoundException, BadRequestException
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


@router.post("/chat")
async def ai_chat(
    data: AIChatRequest,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """AI对话 — SSE流式输出。

    当前为占位实现，返回模拟的流式响应。
    后续接入真实AI模型后替换为实际的流式生成。
    """

    # 创建或获取对话
    if data.conversation_id:
        conversation = await AIService.get_conversation(db, data.conversation_id, user_id)
    else:
        title = data.message[:50] + ("..." if len(data.message) > 50 else "")
        conversation = await AIService.create_conversation(
            db,
            user_id=user_id,
            title=title,
            project_id=data.project_id,
        )

    # 保存用户消息
    await AIService.add_message(
        db,
        conversation_id=conversation.id,
        user_id=user_id,
        role="user",
        content=data.message,
    )

    # 模拟AI流式响应
    async def generate_sse():
        # 模拟AI回复内容
        mock_response = (
            f"您好！我已收到您的消息：\"{data.message[:100]}\"。\n\n"
            f"当前为占位响应，AI模型集成后将返回真实的流式生成内容。"
        )

        # 模拟流式输出（每次输出一个字符）
        for i, char in enumerate(mock_response):
            chunk = {
                "id": str(conversation.id),
                "object": "chat.completion.chunk",
                "created": 0,
                "choices": [
                    {
                        "index": 0,
                        "delta": {"content": char} if i > 0 else {"role": "assistant", "content": char},
                        "finish_reason": None,
                    }
                ],
            }
            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            import asyncio
            await asyncio.sleep(0.01)

        # 发送结束标记
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        generate_sse(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/generate/game-design", response_model=GenerationTaskResponse, status_code=201)
async def generate_game_design(
    data: AIGenerateRequest,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """AI生成游戏设计 — 创建异步生成任务。

    当前为占位实现，创建任务记录后由Celery任务处理。
    """
    task = await AIService.create_generation_task(
        db,
        user_id=user_id,
        task_type="game_design",
        input_params={
            "prompt": data.prompt,
            "model_type": data.model_type,
            "params": data.params or {},
        },
    )
    return task


@router.post("/generate/script", response_model=GenerationTaskResponse, status_code=201)
async def generate_script(
    data: AIGenerateRequest,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """AI生成GDScript — 创建异步生成任务。

    当前为占位实现，创建任务记录后由Celery任务处理。
    """
    task = await AIService.create_generation_task(
        db,
        user_id=user_id,
        task_type="gdscript",
        input_params={
            "prompt": data.prompt,
            "model_type": data.model_type,
            "params": data.params or {},
        },
    )
    return task


@router.get("/tasks/{task_id}", response_model=GenerationTaskResponse)
async def get_task(
    task_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user_id: uuid.UUID = Depends(_get_current_user_id),
):
    """查询AI生成任务状态。"""
    task = await AIService.get_generation_task(db, task_id, user_id)
    return task
