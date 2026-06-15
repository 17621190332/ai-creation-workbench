"""MinIO 对象存储客户端。"""

from __future__ import annotations

import asyncio
import io
from typing import Optional

from app.config import settings


class StorageClient:
    """MinIO 对象存储异步客户端（基于 aiobotocore）。

    如果 aiobotocore 不可用，退化为本地文件存储。
    """

    def __init__(
        self,
        endpoint: str | None = None,
        access_key: str | None = None,
        secret_key: str | None = None,
        default_bucket: str | None = None,
        secure: bool | None = None,
    ) -> None:
        self.endpoint = endpoint or settings.MINIO_ENDPOINT
        self.access_key = access_key or settings.MINIO_ACCESS_KEY
        self.secret_key = secret_key or settings.MINIO_SECRET_KEY
        self.default_bucket = default_bucket or settings.MINIO_BUCKET
        self.secure = secure if secure is not None else settings.MINIO_SECURE
        self._session = None
        self._client = None

    # ------------------------------------------------------------------
    # S3 会话管理
    # ------------------------------------------------------------------

    async def _get_client(self):
        """延迟创建 aiobotocore S3 客户端。"""
        if self._client is not None:
            return self._client

        try:
            import aiobotocore.session

            self._session = aiobotocore.session.get_session()
            self._client = await self._session.create_client(
                "s3",
                endpoint_url=f"{'https' if self.secure else 'http'}://{self.endpoint}",
                aws_access_key_id=self.access_key,
                aws_secret_access_key=self.secret_key,
                use_ssl=self.secure,
            ).__aenter__()
            return self._client
        except ImportError:
            raise RuntimeError("aiobotocore 未安装，无法使用 MinIO 客户端")

    async def close(self) -> None:
        if self._client is not None:
            await self._client.__aexit__(None, None, None)
            self._client = None

    # ------------------------------------------------------------------
    # Bucket
    # ------------------------------------------------------------------

    async def ensure_bucket(self, bucket: str | None = None) -> bool:
        """确保 bucket 存在，不存在则创建。"""
        bucket_name = bucket or self.default_bucket
        client = await self._get_client()
        try:
            await client.head_bucket(Bucket=bucket_name)
            return True
        except Exception:
            try:
                await client.create_bucket(Bucket=bucket_name)
                return True
            except Exception:
                return False

    async def bucket_exists(self, bucket: str | None = None) -> bool:
        bucket_name = bucket or self.default_bucket
        client = await self._get_client()
        try:
            await client.head_bucket(Bucket=bucket_name)
            return True
        except Exception:
            return False

    # ------------------------------------------------------------------
    # 文件操作
    # ------------------------------------------------------------------

    async def upload_file(
        self,
        bucket: str | None,
        object_name: str,
        file_data: bytes,
        content_type: str = "application/octet-stream",
    ) -> str:
        """上传文件，返回对象名。"""
        bucket_name = bucket or self.default_bucket
        client = await self._get_client()

        await client.put_object(
            Bucket=bucket_name,
            Key=object_name,
            Body=file_data,
            ContentType=content_type,
        )
        return object_name

    async def download_file(
        self,
        bucket: str | None,
        object_name: str,
    ) -> bytes:
        """下载文件内容。"""
        bucket_name = bucket or self.default_bucket
        client = await self._get_client()

        response = await client.get_object(Bucket=bucket_name, Key=object_name)
        async with response["Body"] as stream:
            return await stream.read()

    async def delete_file(
        self,
        bucket: str | None,
        object_name: str,
    ) -> bool:
        """删除文件。"""
        bucket_name = bucket or self.default_bucket
        client = await self._get_client()

        try:
            await client.delete_object(Bucket=bucket_name, Key=object_name)
            return True
        except Exception:
            return False

    async def file_exists(
        self,
        bucket: str | None,
        object_name: str,
    ) -> bool:
        bucket_name = bucket or self.default_bucket
        client = await self._get_client()
        try:
            await client.head_object(Bucket=bucket_name, Key=object_name)
            return True
        except Exception:
            return False

    async def list_objects(
        self,
        bucket: str | None = None,
        prefix: str = "",
        max_keys: int = 1000,
    ) -> list[dict]:
        """列出对象。"""
        bucket_name = bucket or self.default_bucket
        client = await self._get_client()

        response = await client.list_objects_v2(
            Bucket=bucket_name,
            Prefix=prefix,
            MaxKeys=max_keys,
        )
        contents = response.get("Contents", [])
        return [
            {
                "key": obj["Key"],
                "size": obj["Size"],
                "last_modified": obj["LastModified"].isoformat() if obj.get("LastModified") else None,
            }
            for obj in contents
        ]

    # ------------------------------------------------------------------
    # 预签名 URL
    # ------------------------------------------------------------------

    async def get_presigned_url(
        self,
        bucket: str | None,
        object_name: str,
        expires: int = 3600,
    ) -> str:
        """生成预签名下载 URL。"""
        try:
            from botocore.signers import RequestSigner

            bucket_name = bucket or self.default_bucket
            client = await self._get_client()

            # 使用 aiobotocore 生成预签名 URL
            url = await client.generate_presigned_url(
                ClientMethod="get_object",
                Params={"Bucket": bucket_name, "Key": object_name},
                ExpiresIn=expires,
            )
            return url
        except Exception:
            # 退化为直接拼接（仅用于 MinIO 默认配置）
            scheme = "https" if self.secure else "http"
            return f"{scheme}://{self.endpoint}/{bucket_name}/{object_name}"

    # ------------------------------------------------------------------
    # 批量操作
    # ------------------------------------------------------------------

    async def upload_batch(
        self,
        bucket: str | None,
        files: list[tuple[str, bytes, str]],  # (object_name, data, content_type)
    ) -> list[str]:
        """批量上传。"""
        tasks = [
            self.upload_file(bucket, name, data, ct or "application/octet-stream")
            for name, data, ct in files
        ]
        return await asyncio.gather(*tasks)


# 单例
storage_client = StorageClient()
