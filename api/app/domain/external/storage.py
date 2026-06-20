import abc


class ObjectStorage(abc.ABC):
    """对象存储统一抽象接口(端口/Port).

    所有具体的对象存储实现(腾讯云COS / RustFS / MinIO 等S3兼容存储)都必须
    实现该接口, 从而让上层业务与具体存储解耦, 可通过配置自由切换底层实现.
    """

    @abc.abstractmethod
    async def init(self) -> None:
        """初始化存储客户端(建立连接, 校验/创建桶等)"""
        raise NotImplementedError

    @abc.abstractmethod
    async def shutdown(self) -> None:
        """释放存储客户端资源"""
        raise NotImplementedError

    @abc.abstractmethod
    async def upload_file(
        self,
        data: bytes,
        object_key: str,
        content_type: str | None = None,
    ) -> str:
        """上传文件.

        :param data: 文件二进制内容
        :param object_key: 对象键(在桶中的完整路径, 如 "avatars/123.png")
        :param content_type: 内容类型(MIME), 不传则由存储自行推断
        :return: 文件可访问的URL
        """
        raise NotImplementedError

    @abc.abstractmethod
    async def download_file(self, object_key: str) -> bytes:
        """下载文件, 返回二进制内容"""
        raise NotImplementedError

    @abc.abstractmethod
    async def delete_file(self, object_key: str) -> None:
        """删除文件"""
        raise NotImplementedError

    @abc.abstractmethod
    async def file_exists(self, object_key: str) -> bool:
        """判断文件是否存在"""
        raise NotImplementedError

    @abc.abstractmethod
    async def get_file_url(self, object_key: str, expires: int = 3600) -> str:
        """获取文件访问URL.

        对于私有桶返回带签名的临时URL, 对于公有桶可返回直链.

        :param object_key: 对象键
        :param expires: 预签名URL有效期(秒), 默认1小时
        """
        raise NotImplementedError
