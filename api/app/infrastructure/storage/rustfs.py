import asyncio
import logging
from typing import Any, Optional

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError

from app.domain.external.storage import ObjectStorage
from core.config import Settings, get_settings


logger = logging.getLogger(__name__)


class RustFS(ObjectStorage):
    """RustFS / S3兼容对象存储适配器(实现 ObjectStorage 端口).

    RustFS 是开源的 S3 协议兼容对象存储, 因此直接复用 boto3 的 S3 客户端,
    只需将 endpoint_url 指向 RustFS 服务地址即可. 同样适用于 MinIO 等其它
    S3 兼容存储. boto3 为同步SDK, 通过 asyncio.to_thread 放入线程池调用.
    """

    def __init__(self):
        """构造函数, 完成配置获取"""
        self._settings: Settings = get_settings()
        self._client: Optional[Any] = None

    async def init(self) -> None:
        """初始化S3客户端, 并确保目标桶存在"""
        if self._client is not None:
            logger.warning("RustFS对象存储客户端已存在, 请勿重复初始化")
            return

        try:
            self._client = boto3.client(
                "s3",
                endpoint_url=self._settings.rustfs_endpoint,
                aws_access_key_id=self._settings.rustfs_access_key,
                aws_secret_access_key=self._settings.rustfs_secret_key,
                region_name=self._settings.rustfs_region,
                # RustFS/MinIO 需使用 path-style 寻址(而非 virtual-host)
                config=Config(s3={"addressing_style": "path"}),
            )

            # 确保桶存在, 不存在则创建
            await self._ensure_bucket()
            logger.info("RustFS对象存储初始化成功")
        except Exception as e:
            logger.error(f"RustFS对象存储初始化失败: {str(e)}")
            raise

    async def _ensure_bucket(self) -> None:
        """校验桶是否存在, 不存在则创建"""
        bucket = self._settings.rustfs_bucket
        try:
            await asyncio.to_thread(self.client.head_bucket, Bucket=bucket)
        except ClientError:
            logger.info(f"桶 {bucket} 不存在, 正在创建...")
            await asyncio.to_thread(self.client.create_bucket, Bucket=bucket)

    async def shutdown(self) -> None:
        """关闭S3客户端"""
        if self._client is not None:
            await asyncio.to_thread(self._client.close)
            self._client = None
            logger.info("关闭RustFS对象存储成功")

    async def upload_file(
        self,
        data: bytes,
        object_key: str,
        content_type: str | None = None,
    ) -> str:
        """上传文件到RustFS, 返回可访问URL"""
        kwargs = {
            "Bucket": self._settings.rustfs_bucket,
            "Key": object_key,
            "Body": data,
        }
        if content_type:
            kwargs["ContentType"] = content_type
        await asyncio.to_thread(self.client.put_object, **kwargs)
        return await self.get_file_url(object_key)

    async def download_file(self, object_key: str) -> bytes:
        """从RustFS下载文件"""
        response = await asyncio.to_thread(
            self.client.get_object,
            Bucket=self._settings.rustfs_bucket,
            Key=object_key,
        )
        return await asyncio.to_thread(response["Body"].read)

    async def delete_file(self, object_key: str) -> None:
        """删除RustFS文件"""
        await asyncio.to_thread(
            self.client.delete_object,
            Bucket=self._settings.rustfs_bucket,
            Key=object_key,
        )

    async def file_exists(self, object_key: str) -> bool:
        """判断RustFS文件是否存在"""
        try:
            await asyncio.to_thread(
                self.client.head_object,
                Bucket=self._settings.rustfs_bucket,
                Key=object_key,
            )
            return True
        except ClientError:
            return False

    async def get_file_url(self, object_key: str, expires: int = 3600) -> str:
        """获取RustFS文件访问URL(预签名)"""
        return await asyncio.to_thread(
            self.client.generate_presigned_url,
            "get_object",
            Params={
                "Bucket": self._settings.rustfs_bucket,
                "Key": object_key,
            },
            ExpiresIn=expires,
        )

    @property
    def client(self) -> Any:
        """获取S3客户端"""
        if self._client is None:
            raise RuntimeError("RustFS对象存储未初始化")
        return self._client
