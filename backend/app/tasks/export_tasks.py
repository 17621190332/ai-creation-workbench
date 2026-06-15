"""导出任务 - Web 导出与清理。"""

from __future__ import annotations

import logging
from typing import Any

from celery.exceptions import SoftTimeLimitExceeded

from app.integrations.godot import godot_client
from app.integrations.storage import storage_client
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True)
def export_web_build(self, project_id: str | dict[str, Any]) -> dict[str, Any]:
    """导出 Godot 项目为 Web 构建并上传到对象存储。

    参数:
        project_id: 项目 ID（str）或包含 project_id 键的字典
    """
    if isinstance(project_id, dict):
        project_id = project_id.get("project_id", "")

    if not project_id:
        return {"status": "failed", "error": "缺少 project_id 参数"}

    try:
        self.update_state(state="PROGRESS", meta={"stage": "checking"})

        available = godot_client.check_godot_available()
        if not available:
            return {"status": "failed", "error": "Godot 不可用"}

        self.update_state(state="PROGRESS", meta={"stage": "exporting"})

        result = godot_client.build_web_export(project_id)

        if not result["success"]:
            return {
                "status": "failed",
                "project_id": project_id,
                "error": result.get("stderr", "导出失败"),
            }

        self.update_state(state="PROGRESS", meta={"stage": "uploading"})

        # 上传导出产物
        await storage_client.ensure_bucket()
        uploaded_files: list[str] = []

        for rel_path in result.get("files", []):
            import os

            full_path = os.path.join(result["export_dir"], rel_path)
            if os.path.isfile(full_path):
                with open(full_path, "rb") as fh:
                    content = fh.read()

                object_name = f"projects/{project_id}/exports/{rel_path}"
                await storage_client.upload_file(
                    bucket=None,
                    object_name=object_name,
                    file_data=content,
                    content_type=_guess_content_type(rel_path),
                )
                uploaded_files.append(object_name)

        # 生成 index.html 的预签名 URL
        index_html = f"projects/{project_id}/exports/index.html"
        playable_url = await storage_client.get_presigned_url(
            bucket=None,
            object_name=index_html,
            expires=86400,
        )

        return {
            "status": "completed",
            "project_id": project_id,
            "playable_url": playable_url,
            "uploaded_files": uploaded_files,
            "file_count": len(uploaded_files),
        }

    except SoftTimeLimitExceeded:
        return {"status": "failed", "error": "任务执行超时"}
    except Exception as exc:
        logger.exception("Web 导出失败")
        return {"status": "failed", "error": str(exc)}


@celery_app.task(bind=True)
def cleanup_expired_exports(self) -> dict[str, Any]:
    """定时清理过期的导出文件。"""
    try:
        # 列出所有导出文件
        objects = await storage_client.list_objects(prefix="projects/")

        # 简单实现：列出所有对象，业务逻辑可按需扩展
        deleted_count = 0
        total_size = 0

        for obj in objects:
            key = obj.get("key", "")
            if not key:
                continue
            total_size += obj.get("size", 0)

        return {
            "status": "completed",
            "total_objects": len(objects),
            "total_size_bytes": total_size,
            "deleted_count": deleted_count,
        }

    except SoftTimeLimitExceeded:
        return {"status": "failed", "error": "任务执行超时"}
    except Exception as exc:
        logger.exception("清理过期导出失败")
        return {"status": "failed", "error": str(exc)}


def _guess_content_type(filename: str) -> str:
    """根据文件扩展名推断 Content-Type。"""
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
        "ico": "image/x-icon",
        "woff": "font/woff",
        "woff2": "font/woff2",
        "ttf": "font/ttf",
        "pak": "application/octet-stream",
    }
    return mapping.get(ext, "application/octet-stream")
