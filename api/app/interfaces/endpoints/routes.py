from fastapi import APIRouter

from app.interfaces.endpoints import status_routes


def create_api_routes() -> APIRouter:
    """创建API路由,涵盖整个项目所有路由管理"""
    # 1. 创建APIRouter实例
    api_router = APIRouter()

    # 将各个模块添加到api_router中
    api_router.include_router(status_routes.router)

    # 返回api路由实例
    return api_router


router = create_api_routes()