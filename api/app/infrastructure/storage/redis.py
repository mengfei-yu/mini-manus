from functools import lru_cache
import logging

from redis.asyncio import Redis

from core.config import get_settings, Settings


logger = logging.getLogger(__name__)

class RedisClient:
    """Redis客户端, 用于完成redis缓存链接&使用"""

    def __init__(self):
        """构造函数, 完成redis客户端的创建"""
        self._client: Redis | None = None
        self._settings: Settings = get_settings()

    async def init(self) -> None:
        """初始化redis客户端"""
        # 判断客户端是否存在,如果存在则表示已经连接上, 无需重复连接
        if self._client:
            logger.warning("Redis客户端已初始化, 无需重复初始化")
            return
        
        try:
            # 创建Redis客户端并连接
            self._client = Redis(
                host=self._settings.redis_host,
                port=self._settings.redis_port,
                password=self._settings.redis_password,
                decode_responses=True
            )

            # 测试连接redis缓存
            await self._client.ping()
            logger.info("Redis客户端初始化成功")
        except Exception as e:
            logger.error(f"Redis客户端初始化失败: {e}")
            raise e
        
    async def shutdown(self) -> None:
        """关闭redis客户端"""
        # 判断客户端是否存在, 如果存在则关闭并设置None
        if self._client is not None:
            await self._client.aclose()
            self._client = None
            logger.info("Redis客户端已关闭")
        else:
            logger.warning("Redis客户端未初始化, 无需关闭") 
        # 清除缓存
        get_redis.cache_clear()

    @property # 只读
    def client(self) -> Redis:
        """只读属性, 返回Redis客户端"""
        if self._client is None:
            raise RuntimeError("Redis客户端未初始化, 请先调用init方法初始化")
        return self._client
    

@lru_cache
def get_redis() -> RedisClient:
    """使用lru_cache装饰器, 创建单例模式, 获取redis实例"""
    return RedisClient()