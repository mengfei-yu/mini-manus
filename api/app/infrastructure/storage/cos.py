import asyncio
import logging
from typing import Optional

from qcloud_cos import CosConfig, CosS3Client

from app.domain.external.storage import ObjectStorage
from core.config import Settings, get_settings


logger = logging.getLogger(__name__)


class Cos(ObjectStorage):
    """腾讯云COS对象存储适配器(实现 ObjectStorage 端口).

    qcloud_cos 为同步SDK, 这里通过 asyncio.to_thread 将阻塞调用放入线程池,
    避免阻塞事件循环.
    """

    def __init__(self):
        """构造函数,完成配置获取+Cos客户端初始化赋值"""
        self._settings: Settings = get_settings()
        self._client: Optional[CosS3Client] = None

    async def init(self) -> None:
        """初始化Cos客户端"""
        # 1. 判断客户端是否存在, 如果存在则记录日志并终止程序
        if self._client is not None:
            logger.warning("Cos腾讯云对象客户端已存在, 请勿重复初始化")
            return

        try:
            # 创建COS客户端
            config = CosConfig(
                Region=self._settings.cos_region,
                SecretId=self._settings.cos_secret_id,
                SecretKey=self._settings.cos_secret_key,
                Token=None,
                Scheme=self._settings.cos_scheme,
            )
            self._client = CosS3Client(config)
            logger.info("Cos腾讯云对象存储初始化成功")
        except Exception as e:
            logger.error(f"Cos腾讯云对象存储初始化失败: {str(e)}")
            raise

    async def shutdown(self) -> None:
        """关闭Cos对象存储"""
        if self._client is not None:
            self._client = None
            logger.info("关闭腾讯云Cos对象存储成功")

    async def upload_file(
        self,
        data: bytes,
        object_key: str,
        content_type: str | None = None,
    ) -> str:
        """上传文件到COS, 返回可访问URL"""
        kwargs = {
            "Bucket": self._settings.cos_bucket,
            "Body": data,
            "Key": object_key,
        }
        if content_type:
            kwargs["ContentType"] = content_type
        await asyncio.to_thread(self.client.put_object, **kwargs)
        return await self.get_file_url(object_key)

    async def download_file(self, object_key: str) -> bytes:
        """从COS下载文件"""
        response = await asyncio.to_thread(
            self.client.get_object,
            Bucket=self._settings.cos_bucket,
            Key=object_key,
        )
        # get_raw_stream() 返回的流为同步IO, 放入线程读取
        return await asyncio.to_thread(response["Body"].get_raw_stream().read)

    async def delete_file(self, object_key: str) -> None:
        """删除COS文件"""
        await asyncio.to_thread(
            self.client.delete_object,
            Bucket=self._settings.cos_bucket,
            Key=object_key,
        )

    async def file_exists(self, object_key: str) -> bool:
        """判断COS文件是否存在"""
        return await asyncio.to_thread(
            self.client.object_exists,
            Bucket=self._settings.cos_bucket,
            Key=object_key,
        )

    async def get_file_url(self, object_key: str, expires: int = 3600) -> str:
        """获取COS文件访问URL(预签名)"""
        return await asyncio.to_thread(
            self.client.get_presigned_url,
            Method="GET",
            Bucket=self._settings.cos_bucket,
            Key=object_key,
            Expired=expires,
        )

    @property
    def client(self) -> CosS3Client:
        """获取Cos对象存储客户端"""
        if self._client is None:
            raise RuntimeError("Cos对象存储未初始化")
        return self._client
