"""游戏构建任务 - Godot 项目构建与 GDScript 验证。"""

from __future__ import annotations

import logging
from typing import Any

from celery.exceptions import SoftTimeLimitExceeded

from app.integrations.godot import godot_client
from app.integrations.storage import storage_client
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True)
def validate_gdscript(self, script_content: str | dict[str, Any]) -> dict[str, Any]:
    """验证 GDScript 语法。

    参数:
        script_content: GDScript 源码（str）或包含 script_content 键的字典
    """
    if isinstance(script_content, dict):
        script_content = script_content.get("script_content", "")

    if not script_content or not script_content.strip():
        return {"status": "failed", "error": "缺少 script_content 参数"}

    try:
        self.update_state(state="PROGRESS", meta={"stage": "validating"})

        result = godot_client.validate_script(script_content)

        return {
            "status": "completed" if result["valid"] else "failed",
            "valid": result["valid"],
            "errors": result["errors"],
        }

    except SoftTimeLimitExceeded:
        return {"status": "failed", "error": "任务执行超时"}
    except Exception as exc:
        logger.exception("验证 GDScript 失败")
        return {"status": "failed", "error": str(exc)}


@celery_app.task(bind=True)
def build_godot_project(self, project_id: str | dict[str, Any]) -> dict[str, Any]:
    """构建 Godot 项目为 Web 导出。

    参数:
        project_id: 项目 ID（str）或包含 project_id 键的字典
    """
    if isinstance(project_id, dict):
        project_id = project_id.get("project_id", "")

    if not project_id:
        return {"status": "failed", "error": "缺少 project_id 参数"}

    try:
        self.update_state(state="PROGRESS", meta={"stage": "checking_godot"})

        # 检查 Godot 可用性
        available = godot_client.check_godot_available()
        if not available:
            return {"status": "failed", "error": "Godot 不可用"}

        self.update_state(state="PROGRESS", meta={"stage": "building"})

        # 执行 Web 导出
        result = godot_client.build_web_export(project_id)

        if result["success"]:
            self.update_state(state="PROGRESS", meta={"stage": "uploading"})

            # 上传导出文件到 MinIO
            await storage_client.ensure_bucket()
            for rel_path in result.get("files", []):
                import os
                full_path = os.path.join(result["export_dir"], rel_path)
                if os.path.isfile(full_path):
                    with open(full_path, "rb") as fh:
                        content = fh.read()
                    await storage_client.upload_file(
                        bucket=None,
                        object_name=f"projects/{project_id}/exports/{rel_path}",
                        file_data=content,
                        content_type=self._guess_content_type(rel_path),
                    )

            result["uploaded"] = True

        return {
            "status": "completed" if result["success"] else "failed",
            "project_id": project_id,
            "export_result": result,
        }

    except SoftTimeLimitExceeded:
        return {"status": "failed", "error": "任务执行超时"}
    except Exception as exc:
        logger.exception("构建 Godot 项目失败")
        return {"status": "failed", "error": str(exc)}

    @staticmethod
    def _guess_content_type(filename: str) -> str:
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        mapping = {
            "html": "text/html",
            "js": "application/javascript",
            "wasm": "application/wasm",
            "json": "application/json",
            "png": "image/png",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "css": "text/css",
            "svg": "image/svg+xml",
        }
        return mapping.get(ext, "application/octet-stream")
