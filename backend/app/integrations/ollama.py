"""Ollama API 客户端 - 用于本地 LLM 推理。"""

from __future__ import annotations

import asyncio
import json
from typing import Any, AsyncIterator, Optional

import aiohttp
from aiohttp import ClientTimeout

from app.config import settings


class OllamaClient:
    """Ollama API 客户端，封装 generate / chat / 模型管理接口。"""

    def __init__(
        self,
        base_url: str | None = None,
        default_model: str | None = None,
        timeout: int = 300,
    ) -> None:
        self.base_url = (base_url or settings.OLLAMA_HOST).rstrip("/")
        self.default_model = default_model or settings.OLLAMA_MODEL
        self._timeout = ClientTimeout(total=timeout)

    # ------------------------------------------------------------------
    # 内部工具
    # ------------------------------------------------------------------

    async def _request(
        self,
        method: str,
        path: str,
        json_body: dict | None = None,
    ) -> dict:
        url = f"{self.base_url}{path}"
        async with aiohttp.ClientSession(timeout=self._timeout) as session:
            async with session.request(method, url, json=json_body) as resp:
                resp.raise_for_status()
                return await resp.json()

    async def _stream_request(
        self,
        method: str,
        path: str,
        json_body: dict,
    ) -> AsyncIterator[dict]:
        url = f"{self.base_url}{path}"
        async with aiohttp.ClientSession(timeout=self._timeout) as session:
            async with session.request(method, url, json=json_body) as resp:
                resp.raise_for_status()
                async for line in resp.content:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        yield json.loads(line)
                    except json.JSONDecodeError:
                        continue

    # ------------------------------------------------------------------
    # 生成接口
    # ------------------------------------------------------------------

    async def generate(
        self,
        prompt: str,
        model: str | None = None,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> dict:
        """非流式文本生成。"""
        payload: dict[str, Any] = {
            "model": model or self.default_model,
            "prompt": prompt,
            "stream": False,
        }
        if system_prompt is not None:
            payload["system"] = system_prompt
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        payload.update(kwargs)
        return await self._request("POST", "/api/generate", json_body=payload)

    async def generate_stream(
        self,
        prompt: str,
        model: str | None = None,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        **kwargs: Any,
    ) -> AsyncIterator[str]:
        """流式文本生成，逐 token 产出。"""
        payload: dict[str, Any] = {
            "model": model or self.default_model,
            "prompt": prompt,
            "stream": True,
        }
        if system_prompt is not None:
            payload["system"] = system_prompt
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        payload.update(kwargs)

        async for chunk in self._stream_request("POST", "/api/generate", json_body=payload):
            token = chunk.get("response", "")
            if token:
                yield token
            if chunk.get("done", False):
                break

    async def chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float | None = None,
        stream: bool = False,
        **kwargs: Any,
    ) -> dict:
        """Ollama Chat API (兼容 OpenAI 消息格式)。"""
        payload: dict[str, Any] = {
            "model": model or self.default_model,
            "messages": messages,
            "stream": stream,
        }
        if temperature is not None:
            payload["temperature"] = temperature
        payload.update(kwargs)
        return await self._request("POST", "/api/chat", json_body=payload)

    # ------------------------------------------------------------------
    # 模型管理
    # ------------------------------------------------------------------

    async def list_models(self) -> list[dict]:
        """列出已拉取的模型。"""
        data = await self._request("GET", "/api/tags")
        return data.get("models", [])

    async def pull_model(self, model_name: str, insecure: bool = False) -> dict:
        """拉取模型。"""
        payload = {"name": model_name, "insecure": insecure, "stream": False}
        return await self._request("POST", "/api/pull", json_body=payload)

    async def delete_model(self, model_name: str) -> dict:
        """删除模型。"""
        return await self._request("DELETE", f"/api/delete", json_body={"name": model_name})

    async def show_model(self, model_name: str) -> dict:
        """查看模型详情。"""
        return await self._request("POST", "/api/show", json_body={"name": model_name})

    # ------------------------------------------------------------------
    # 健康检查
    # ------------------------------------------------------------------

    async def check_health(self) -> bool:
        """检查 Ollama 服务是否可用。"""
        try:
            # 部分 Ollama 版本没有 /api/health，退而用 /api/tags 探测
            url = f"{self.base_url}/api/tags"
            async with aiohttp.ClientSession(timeout=ClientTimeout(total=5)) as session:
                async with session.get(url) as resp:
                    return resp.status == 200
        except Exception:
            return False

    async def get_version(self) -> dict | None:
        """获取 Ollama 版本信息。"""
        try:
            url = f"{self.base_url}/api/version"
            async with aiohttp.ClientSession(timeout=ClientTimeout(total=5)) as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    return None
        except Exception:
            return None


# 单例
ollama_client = OllamaClient()
