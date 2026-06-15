"""AI 异步任务 - 文本生成、图像生成、游戏设计。"""

from __future__ import annotations

import logging
from typing import Any

from celery.exceptions import SoftTimeLimitExceeded

from app.config import settings
from app.integrations.ollama import ollama_client
from app.integrations.comfyui import comfyui_client
from app.integrations.storage import storage_client
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)

# ------------------------------------------------------------------
# 文本生成
# ------------------------------------------------------------------


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10)
def generate_game_design(self, params: dict[str, Any]) -> dict[str, Any]:
    """生成游戏设计文档。

    params:
        prompt (str): 用户需求描述
        model (str, optional): 模型名
        game_type (str, optional): 游戏类型
        temperature (float, optional): 温度
        max_tokens (int, optional): 最大 token
    """
    prompt = params.get("prompt", "")
    if not prompt:
        return {"status": "failed", "error": "缺少 prompt 参数"}

    system_prompt = params.get(
        "system_prompt",
        "你是一个专业的游戏设计师。请根据用户需求，生成详细的游戏设计文档，"
        "包括玩法机制、美术风格、技术架构等内容。",
    )

    try:
        self.update_state(state="PROGRESS", meta={"stage": "generating_design"})

        result = ollama_client.generate(
            prompt=prompt,
            model=params.get("model", settings.OLLAMA_MODEL),
            system_prompt=system_prompt,
            temperature=params.get("temperature", 0.7),
            max_tokens=params.get("max_tokens", 4096),
        )

        self.update_state(state="PROGRESS", meta={"stage": "done"})

        return {
            "status": "completed",
            "design": result.get("response", ""),
            "model": result.get("model", ""),
            "usage": {
                "prompt_tokens": result.get("prompt_eval_count", 0),
                "completion_tokens": result.get("eval_count", 0),
            },
        }

    except SoftTimeLimitExceeded:
        return {"status": "failed", "error": "任务执行超时"}
    except Exception as exc:
        logger.exception("生成游戏设计失败")
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            return {"status": "failed", "error": f"已达最大重试次数: {str(exc)}"}


# ------------------------------------------------------------------
# GDScript 代码生成
# ------------------------------------------------------------------


@celery_app.task(bind=True)
def generate_gdscript_code(self, params: dict[str, Any]) -> dict[str, Any]:
    """生成 GDScript 游戏脚本代码。

    params:
        requirement (str): 功能需求描述
        model (str, optional): 模型名
        temperature (float, optional): 温度
    """
    requirement = params.get("requirement", "")
    if not requirement:
        return {"status": "failed", "error": "缺少 requirement 参数"}

    system_prompt = (
        "你是一个精通 Godot 4.4 和 GDScript 的游戏开发专家。"
        "请根据功能需求生成完整的 GDScript 代码，包含必要的注释。"
        "只输出代码，不要包含 markdown 代码块标记。"
        "代码应遵循 Godot 最佳实践和 GDScript 风格指南。"
    )

    try:
        self.update_state(state="PROGRESS", meta={"stage": "generating_script"})

        result = ollama_client.generate(
            prompt=requirement,
            model=params.get("model", settings.OLLAMA_MODEL),
            system_prompt=system_prompt,
            temperature=params.get("temperature", 0.3),
            max_tokens=params.get("max_tokens", 2048),
        )

        self.update_state(state="PROGRESS", meta={"stage": "done"})

        return {
            "status": "completed",
            "script": result.get("response", ""),
            "model": result.get("model", ""),
            "usage": {
                "prompt_tokens": result.get("prompt_eval_count", 0),
                "completion_tokens": result.get("eval_count", 0),
            },
        }

    except SoftTimeLimitExceeded:
        return {"status": "failed", "error": "任务执行超时"}
    except Exception as exc:
        logger.exception("生成 GDScript 失败")
        return {"status": "failed", "error": str(exc)}


# ------------------------------------------------------------------
# 游戏图像生成
# ------------------------------------------------------------------


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def generate_game_image(self, params: dict[str, Any]) -> dict[str, Any]:
    """通过 ComfyUI 生成游戏图像资源。

    params:
        prompt (str): 正向提示词
        negative_prompt (str, optional): 反向提示词
        width (int, optional): 图像宽度
        height (int, optional): 图像高度
        steps (int, optional): 采样步数
        cfg (float, optional): CFG 缩放
        seed (int, optional): 随机种子
        workflow_name (str, optional): 工作流文件名
        output_key (str, optional): 存储键名
    """
    prompt = params.get("prompt", "")
    if not prompt:
        return {"status": "failed", "error": "缺少 prompt 参数"}

    try:
        self.update_state(state="PROGRESS", meta={"stage": "generating_image"})

        image_bytes = comfyui_client.generate_image(
            prompt=prompt,
            negative_prompt=params.get("negative_prompt"),
            width=params.get("width", 1024),
            height=params.get("height", 1024),
            steps=params.get("steps", 20),
            cfg=params.get("cfg", 7.0),
            seed=params.get("seed"),
            workflow_name=params.get("workflow_name", "txt2img.json"),
        )

        self.update_state(state="PROGRESS", meta={"stage": "uploading"})

        # 上传到 MinIO
        output_key = params.get("output_key", f"generated/images/{self.request.id}.png")
        await storage_client.ensure_bucket()
        await storage_client.upload_file(
            bucket=None,
            object_name=output_key,
            file_data=image_bytes,
            content_type="image/png",
        )

        # 生成预签名 URL
        presigned_url = await storage_client.get_presigned_url(
            bucket=None, object_name=output_key, expires=86400
        )

        self.update_state(state="PROGRESS", meta={"stage": "done"})

        return {
            "status": "completed",
            "output_key": output_key,
            "url": presigned_url,
            "size": len(image_bytes),
        }

    except SoftTimeLimitExceeded:
        return {"status": "failed", "error": "任务执行超时"}
    except Exception as exc:
        logger.exception("生成游戏图像失败")
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            return {"status": "failed", "error": f"已达最大重试次数: {str(exc)}"}


# ------------------------------------------------------------------
# 健康检查
# ------------------------------------------------------------------


@celery_app.task(bind=True)
def health_check_ai_services(self) -> dict[str, Any]:
    """定时检查 AI 服务健康状态。"""
    results: dict[str, Any] = {}

    # Ollama
    try:
        ollama_ok = ollama_client.check_health()
        results["ollama"] = {"healthy": ollama_ok}
    except Exception as exc:
        results["ollama"] = {"healthy": False, "error": str(exc)}

    # ComfyUI
    try:
        comfyui_ok = comfyui_client.check_health()
        results["comfyui"] = {"healthy": comfyui_ok}
    except Exception as exc:
        results["comfyui"] = {"healthy": False, "error": str(exc)}

    return {"status": "completed", "services": results}
