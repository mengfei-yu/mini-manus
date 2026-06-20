import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from app.application.errors.exceptions import AppException

from app.interfaces.schemas.base import Response

logger = logging.getLogger(__name__)
def register_exception_handlers(app: FastAPI) -> None:
    """处理项目中所有的异常并进行统一处理,覆盖:自定义业务状态异常,HTTP异常,通用异常"""

    @app.exception_handler(AppException)
    async def app_exception_handler(req: Request, e: AppException) -> JSONResponse:
        """处理项目中抛出的自定义业务状态异常,将状态统一响应结构"""
        logger.error(f"AppException: {e.msg}")
        return JSONResponse(
            status_code=e.code,
            content=Response(
                code=e.code,
                message=e.msg,
                data = {}
            ).model_dump()
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(req: Request, e: HTTPException) -> JSONResponse:
        """处理项目中抛出的HTTP异常,将状态统一响应结构"""
        logger.error(f"HTTPException: {e.detail}")
        return JSONResponse(
            status_code=e.status_code,
            content=Response(
                code=e.status_code,
                message=e.detail,
                data = {}
            ).model_dump()
        )

    @app.exception_handler(Exception)
    async def exception_handler(req: Request, e: Exception) -> JSONResponse:
        """处理项目中抛出的未定义的任意异常,将状态码统一设置为500"""
        logger.error(f"Exception: {str(e)}")
        return JSONResponse(
            status_code=500,
            content=Response(
                code=500,
                message="服务器内部错误",
                data = {}
            ).model_dump()
        )

        
