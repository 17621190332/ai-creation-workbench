"""AI服务（对话管理和生成任务管理）。"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.generation import Conversation, Message, GenerationTask


class AIService:
    """AI服务类，封装对话管理和生成任务管理。"""

    # ---- 对话管理 ----

    @staticmethod
    async def create_conversation(
        db: AsyncSession,
        user_id: uuid.UUID,
        title: str,
        model: str = "default",
        project_id: uuid.UUID | None = None,
    ) -> Conversation:
        """创建新对话。"""
        conversation = Conversation(
            user_id=user_id,
            project_id=project_id,
            title=title,
            model=model,
        )
        db.add(conversation)
        await db.flush()
        await db.refresh(conversation)
        return conversation

    @staticmethod
    async def get_conversation(
        db: AsyncSession, conversation_id: uuid.UUID, user_id: uuid.UUID
    ) -> Conversation:
        """获取对话详情。

        Raises:
            NotFoundException: 对话不存在
        """
        result = await db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        conversation = result.scalar_one_or_none()
        if conversation is None:
            raise NotFoundException("对话不存在", "CONVERSATION_NOT_FOUND")
        return conversation

    @staticmethod
    async def add_message(
        db: AsyncSession,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
        role: str,
        content: str,
        content_type: str = "text",
        metadata: dict | None = None,
        tokens_count: int | None = None,
    ) -> Message:
        """向对话添加消息。"""
        # 验证对话存在且属于该用户
        await AIService.get_conversation(db, conversation_id, user_id)

        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            content_type=content_type,
            metadata=metadata or {},
            tokens_count=tokens_count,
        )
        db.add(message)

        # 更新对话的消息计数
        conversation = await AIService.get_conversation(db, conversation_id, user_id)
        conversation.message_count = (conversation.message_count or 0) + 1

        await db.flush()
        await db.refresh(message)
        return message

    @staticmethod
    async def get_conversation_messages(
        db: AsyncSession,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> list[Message]:
        """获取对话的所有消息。"""
        await AIService.get_conversation(db, conversation_id, user_id)

        result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
        )
        return list(result.scalars().all())

    # ---- 生成任务管理 ----

    @staticmethod
    async def create_generation_task(
        db: AsyncSession,
        user_id: uuid.UUID,
        task_type: str,
        input_params: dict,
        project_id: uuid.UUID | None = None,
    ) -> GenerationTask:
        """创建AI生成任务。"""
        task = GenerationTask(
            user_id=user_id,
            project_id=project_id,
            task_type=task_type,
            status="pending",
            input_params=input_params,
        )
        db.add(task)
        await db.flush()
        await db.refresh(task)
        return task

    @staticmethod
    async def get_generation_task(
        db: AsyncSession, task_id: uuid.UUID, user_id: uuid.UUID
    ) -> GenerationTask:
        """获取生成任务状态。

        Raises:
            NotFoundException: 任务不存在
        """
        result = await db.execute(
            select(GenerationTask).where(
                GenerationTask.id == task_id,
                GenerationTask.user_id == user_id,
            )
        )
        task = result.scalar_one_or_none()
        if task is None:
            raise NotFoundException("生成任务不存在", "TASK_NOT_FOUND")
        return task
