from functools import lru_cache
import logging
from typing import Optional, AsyncGenerator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from core.config import get_settings


logger = logging.getLogger(__name__)

class Postgres:
    """Postgres数据库基础类,用于完成数据库连接等配置操作"""

    def __init__(self):
        """构造函数,完成postgres数据库引擎,会话工厂的创建"""
        self._engine: Optional[AsyncEngine] = None
        self._session_factory: Optional[async_sessionmaker] = None
        self._settings = get_settings()

    async def init(self) -> None:
        """初始化数据库连接"""
        if self._engine is not None:
            logger.warning(f"数据库引擎已初始化,无需重复操作")
            return
        
        try:
            # 创建异步引擎
            logger.info("正在初始化数据库连接...")
            self._engine = create_async_engine(
                self._settings.sqlalchemy_database_uri,
                echo=self._settings.sqlalchemy_echo,
                # future=True,
            )

            # 创建会话工厂
            self._session_factory = async_sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self._engine,
            )
            logger.info("数据库会话工厂创建完毕")

            # 连接数据库并执行预操作
            async with self._engine.begin() as async_conn:
                # 检查是否安装uuid扩展,如果没有的话则安装
                await async_conn.execute(text("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\";"))
                logger.info("数据库初始化完成并安装uuid-ossp扩展")
        except Exception as e:
            logger.error(f"数据库初始化失败,请检查配置信息: {str(e)}")
            raise e

    
    async def shutdown(self) -> None:
        """关闭数据库连接"""
        if self._engine is None:
            logger.warning(f"数据库引擎未初始化,无需关闭")
            return
        
        try:
            logger.info("正在关闭数据库连接...")
            await self._engine.dispose()
            self._engine = None
            self._session_factory = None
            logger.info("数据库连接已关闭")

            get_postgres.cache_clear()
        except Exception as e:
            logger.error(f"数据库关闭失败: {str(e)}")

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        """只读属性,获取数据库会话工厂"""
        if self._session_factory is None:
            raise RuntimeError("数据库会话工厂未初始化,请先调用init方法")
        return self._session_factory

@lru_cache   
def get_postgres() -> Postgres:
    """使用lru_cache装饰器, 创建单例模式, 获取Postgres实例"""
    return Postgres()

async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastrAPI依赖注入, 用于再每个请求中异步获取数据库会话实例, 确保会话再正确使用后被关闭"""
    
    # 获取引擎和会话
    db = get_postgres()
    session_factory = db.session_factory

    # 创建会话上下文,再上下文内完成数据提交
    async with session_factory() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"数据库会话提交失败: {str(e)}")
            await session.rollback()
            raise e
