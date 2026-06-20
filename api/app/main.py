import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infrastructure.storage import get_storage
from app.infrastructure.storage.postgres import get_postgres
from app.infrastructure.storage.redis import get_redis
from app.interfaces.endpoints.routes import router
from core.config import get_settings
from app.infrastructure.logging.logging import setup_logging
from contextlib import asynccontextmanager
from app.interfaces.errors.exception_handlers import register_exception_handlers


# 加载配置信息
settings = get_settings()

# 初始化日志系统
setup_logging()
logger = logging.getLogger()

# 3. 定义FastAPI路由标签
openapi_tags = [
    {
        "name": "状态模块",
        "description": "包含 **状态监测** 等API 接口, 用于监测系统的运行状态."
    }
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    初始化项目, 启动项目时执行
    创建FastAPI应用程序生命周期上下文管理
    """
    # 日志打印代码已经开始执行
    logger.info("初始化项目...")

    # 初始化Redis缓存客户端
    await get_redis().init()

    # 初始化数据库
    await get_postgres().init()

    # 初始化对象存储(按配置 STORAGE_PROVIDER 选择 cos / rustfs)
    await get_storage().init()

    # ToDo:: 内容

    try:
        logger.info("初始化项目2...")
        yield
        logger.info("初始化项目3...")
    except Exception as e:
        logger.error(f"项目初始化失败: {e}")
        raise e
    finally:
        # 应用关闭时执行
        await get_redis().shutdown()
        await get_postgres().shutdown()
        await get_storage().shutdown()
        logger.info("项目正在关闭")


# 创建FastAPI应用实例
app = FastAPI(
    title="通用智能体",
    description="此项目是一个通用AI Agent系统, 可以完全私有化部署, 使用A2A+MCP链接Agent/Tool, 同时支持再沙箱中运行各种内置工具和操作",
    lifespan=lifespan,
    openapi_tags=openapi_tags,
    version="1.0.0"
)

# 配置CORS中间件, 解决跨域问题
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册错误处理器
register_exception_handlers(app)

# 集成路由
app.include_router(router, prefix="/api")