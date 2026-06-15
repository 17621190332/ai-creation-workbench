"""ComfyUI API 客户端 - 用于 AI 图像/视频生成。"""

from __future__ import annotations

import asyncio
import io
import json
import os
import time
import uuid
from typing import Any, Optional

import aiohttp
from aiohttp import ClientTimeout

from app.config import settings


class ComfyUIClient:
    """ComfyUI API 客户端，封装工作流提交与结果获取。"""

    # 默认工作流目录
    WORKFLOWS_DIR = os.environ.get(
        "COMFYUI_WORKFLOWS_DIR", "/app/ai-services/comfyui/workflows/"
    )

    def __init__(
        self,
        base_url: str | None = None,
        timeout: int = 600,
    ) -> None:
        self.base_url = (base_url or settings.COMFYUI_HOST).rstrip("/")
        self._timeout = ClientTimeout(total=timeout)

    # ------------------------------------------------------------------
    # 内部工具
    # ------------------------------------------------------------------

    @staticmethod
    def _generate_client_id() -> str:
        return str(uuid.uuid4())

    async def _request(
        self,
        method: str,
        path: str,
        json_body: dict | None = None,
        timeout: int | None = None,
    ) -> dict | bytes | None:
        url = f"{self.base_url}{path}"
        t = ClientTimeout(total=timeout) if timeout else self._timeout
        async with aiohttp.ClientSession(timeout=t) as session:
            async with session.request(method, url, json=json_body) as resp:
                resp.raise_for_status()
                ct = resp.content_type or ""
                if "application/json" in ct:
                    return await resp.json()
                return await resp.read()

    # ------------------------------------------------------------------
    # 工作流
    # ------------------------------------------------------------------

    async def load_workflow(self, name: str) -> dict:
        """从本地文件加载预定义工作流 JSON。"""
        file_path = os.path.join(self.WORKFLOWS_DIR, name)
        if not os.path.isfile(file_path):
            # 也尝试直接传入完整路径
            if not name.endswith(".json"):
                file_path = os.path.join(self.WORKFLOWS_DIR, f"{name}.json")
            if not os.path.isfile(file_path):
                raise FileNotFoundError(f"工作流文件不存在: {file_path}")

        with open(file_path, "r", encoding="utf-8") as fh:
            return json.load(fh)

    def _inject_prompt(
        self,
        workflow: dict,
        prompt: str,
        negative_prompt: str | None = None,
        width: int = 1024,
        height: int = 1024,
        steps: int = 20,
        cfg: float = 7.0,
        seed: int | None = None,
    ) -> dict:
        """向工作流注入参数。

        约定：
        - 节点 class_type == "CLIPTextEncode" 且 _meta.title 包含 "Positive" → positive
        - 节点 class_type == "CLIPTextEncode" 且 _meta.title 包含 "Negative" → negative
        - 节点 class_type == "EmptyLatentImage" → width/height/batch_size
        - 节点 class_type == "KSampler" → steps/cfg/seed
        """
        for _node_id, node in workflow.items():
            class_type = node.get("class_type", "")
            meta = node.get("_meta", {})
            title = (meta.get("title", "") if isinstance(meta, dict) else "").lower()
            inputs = node.setdefault("inputs", {})

            if class_type == "CLIPTextEncode":
                if "negative" in title or "neg" in title:
                    inputs["text"] = negative_prompt or ""
                elif "positive" in title or "pos" in title:
                    inputs["text"] = prompt

            elif class_type == "EmptyLatentImage":
                inputs["width"] = width
                inputs["height"] = height

            elif class_type == "KSampler":
                inputs["steps"] = steps
                inputs["cfg"] = cfg
                if seed is not None:
                    inputs["seed"] = seed

        return workflow

    # ------------------------------------------------------------------
    # 提交 & 轮询
    # ------------------------------------------------------------------

    async def queue_prompt(self, workflow: dict) -> str:
        """提交工作流到 ComfyUI 队列，返回 prompt_id。"""
        client_id = self._generate_client_id()
        payload = {"prompt": workflow, "client_id": client_id}
        result = await self._request("POST", "/prompt", json_body=payload)
        if not isinstance(result, dict):
            raise RuntimeError("ComfyUI 返回异常响应")
        prompt_id = result.get("prompt_id")
        if not prompt_id:
            raise RuntimeError(f"ComfyUI 未返回 prompt_id: {result}")
        return prompt_id

    async def get_progress(self, prompt_id: str) -> dict:
        """查询执行进度。"""
        history = await self._request("GET", f"/history/{prompt_id}")
        if not isinstance(history, dict):
            return {"status": "pending"}
        return history.get(prompt_id, {"status": "pending"})

    async def wait_for_result(
        self,
        prompt_id: str,
        poll_interval: float = 1.0,
        max_wait: float = 300.0,
    ) -> dict:
        """轮询直到任务完成。"""
        start = time.monotonic()
        while True:
            progress = await self.get_progress(prompt_id)
            status = progress.get("status", {})

            # status 可能是 dict 或字符串
            if isinstance(status, dict):
                if status.get("completed", False):
                    return progress
            elif status == "completed":
                return progress

            if time.monotonic() - start > max_wait:
                raise TimeoutError(f"ComfyUI 任务超时: {prompt_id}")

            await asyncio.sleep(poll_interval)

    async def get_result(self, prompt_id: str) -> bytes:
        """获取生成结果（首张图片）。"""
        progress = await self.wait_for_result(prompt_id)
        outputs = progress.get("outputs", {})
        for _node_id, node_output in outputs.items():
            images = node_output.get("images", [])
            if images:
                image_info = images[0]
                filename = image_info.get("filename")
                subfolder = image_info.get("subfolder", "")
                folder_type = image_info.get("type", "output")

                params = {"filename": filename, "subfolder": subfolder, "type": folder_type}
                result = await self._request("GET", "/view", json_body=params)
                if isinstance(result, bytes):
                    return result

        raise RuntimeError(f"未能从 prompt_id={prompt_id} 获取图片结果")

    # ------------------------------------------------------------------
    # 高层封装：一步生成
    # ------------------------------------------------------------------

    async def generate_image(
        self,
        prompt: str,
        negative_prompt: str | None = None,
        width: int = 1024,
        height: int = 1024,
        steps: int = 20,
        cfg: float = 7.0,
        seed: int | None = None,
        workflow_name: str = "txt2img.json",
    ) -> bytes:
        """端到端文生图。

        1. 加载工作流
        2. 注入参数
        3. 提交队列
        4. 轮询结果
        5. 下载图片
        """
        workflow = await self.load_workflow(workflow_name)
        workflow = self._inject_prompt(
            workflow,
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=width,
            height=height,
            steps=steps,
            cfg=cfg,
            seed=seed,
        )
        prompt_id = await self.queue_prompt(workflow)
        return await self.get_result(prompt_id)

    # ------------------------------------------------------------------
    # 其他 API
    # ------------------------------------------------------------------

    async def check_health(self) -> bool:
        """检查 ComfyUI 服务是否可用。"""
        try:
            url = f"{self.base_url}/system_stats"
            async with aiohttp.ClientSession(timeout=ClientTimeout(total=5)) as session:
                async with session.get(url) as resp:
                    return resp.status == 200
        except Exception:
            return False

    async def get_system_stats(self) -> dict | None:
        """获取系统状态。"""
        try:
            url = f"{self.base_url}/system_stats"
            async with aiohttp.ClientSession(timeout=ClientTimeout(total=5)) as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    return None
        except Exception:
            return None

    async def interrupt(self) -> None:
        """中断当前执行。"""
        await self._request("POST", "/interrupt")

    async def free_memory(self, unload_models: bool = False, free_memory: bool = False) -> None:
        """释放显存。"""
        await self._request(
            "POST",
            "/free",
            json_body={"unload_models": unload_models, "free_memory": free_memory},
        )


# 单例
comfyui_client = ComfyUIClient()
