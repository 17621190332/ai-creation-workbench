"""Celery 应用配置。"""

from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.config import settings


celery_app = Celery(
    "ai_creation_workbench",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.ai_tasks",
        "app.tasks.game_tasks",
        "app.tasks.export_tasks",
    ],
)

# ------------------------------------------------------------------
# 全局配置
# ------------------------------------------------------------------

celery_app.conf.update(
    # 序列化
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    # 时区
    timezone="Asia/Shanghai",
    enable_utc=True,
    # 任务超时
    task_soft_time_limit=600,   # 软超时（可捕获 SoftTimeLimitExceeded）
    task_time_limit=900,        # 硬超时（强制杀死）
    # 结果过期
    result_expires=3600,        # 1 小时
    result_extended=True,       # 记录额外元数据
    # 重试
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    # 任务追踪
    task_track_started=True,
    # Worker 预取
    worker_prefetch_multiplier=1,
    # 任务路由
    task_routes={
        "app.tasks.ai_tasks.*": {"queue": "ai"},
        "app.tasks.game_tasks.*": {"queue": "game"},
        "app.tasks.export_tasks.*": {"queue": "export"},
    },
    # 结果后端配置
    redis_max_connections=20,
    redis_socket_connect_timeout=5,
    # Broker 配置
    broker_transport_options={
        "visibility_timeout": 3600,
        "max_retries": 5,
        "interval_start": 0,
        "interval_step": 0.5,
        "interval_max": 3,
    },
)

# ------------------------------------------------------------------
# 定时任务 (Celery Beat)
# ------------------------------------------------------------------

celery_app.conf.beat_schedule = {
    # 每小时清理过期导出文件
    "cleanup-expired-exports": {
        "task": "app.tasks.export_tasks.cleanup_expired_exports",
        "schedule": crontab(minute=0, hour="*/1"),
        "options": {"queue": "export"},
    },
    # 每 5 分钟检查 AI 服务健康状态
    "health-check-ai-services": {
        "task": "app.tasks.ai_tasks.health_check_ai_services",
        "schedule": crontab(minute="*/5"),
        "options": {"queue": "ai"},
    },
}
