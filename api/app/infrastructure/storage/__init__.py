"""对象存储模块.

通过 get_storage() 工厂按配置(STORAGE_PROVIDER)返回对应的对象存储单例实例,
上层业务统一面向 ObjectStorage 抽象接口编程, 实现底层存储的自由切换.
"""

from functools import lru_cache

from app.domain.external.storage import ObjectStorage
from app.infrastructure.storage.cos import Cos
from app.infrastructure.storage.rustfs import RustFS
from core.config import get_settings


# 存储提供商 -> 实现类的注册表, 新增S3兼容存储时在此登记即可
_STORAGE_PROVIDERS: dict[str, type[ObjectStorage]] = {
    "cos": Cos,
    "rustfs": RustFS,
}


@lru_cache
def get_storage() -> ObjectStorage:
    """工厂方法: 按配置返回对象存储单例实例.

    使用 lru_cache 保证全局单例, 通过 .env 中的 STORAGE_PROVIDER 切换实现.
    """
    provider = get_settings().storage_provider.lower()
    storage_cls = _STORAGE_PROVIDERS.get(provider)
    if storage_cls is None:
        raise ValueError(
            f"不支持的对象存储类型: {provider}, "
            f"可选值: {list(_STORAGE_PROVIDERS.keys())}"
        )
    return storage_cls()
