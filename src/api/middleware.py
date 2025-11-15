"""
API 中间件配置

包括:
- CORS 中间件：跨域支持
- 日志中间件：请求/响应日志记录
- 异常处理中间件：统一错误响应
"""

import time
import traceback
from datetime import datetime
from typing import Callable

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from src.utils.logger import get_logger

# 模块日志
logger = get_logger("api.middleware", "api")


class LoggingMiddleware(BaseHTTPMiddleware):
    """日志记录中间件"""

    async def dispatch(self, request: Request, call_next: Callable):
        """
        记录请求和响应信息

        Args:
            request: 请求对象
            call_next: 下一个中间件或路由处理函数
        """
        # 记录请求开始
        start_time = time.time()
        request_id = request.headers.get("X-Request-ID", str(time.time()))

        logger.info(
            f"[{request_id}] {request.method} {request.url.path} - 开始处理",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "client": request.client.host if request.client else "unknown",
            },
        )

        try:
            # 执行请求处理
            response = await call_next(request)

            # 计算处理时间
            duration = time.time() - start_time

            # 记录响应
            logger.info(
                f"[{request_id}] {request.method} {request.url.path} - "
                f"完成 {response.status_code} ({duration:.2f}s)",
                extra={
                    "request_id": request_id,
                    "status_code": response.status_code,
                    "duration": duration,
                },
            )

            # 添加响应头
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = f"{duration:.3f}"

            return response

        except Exception as e:
            # 记录异常
            duration = time.time() - start_time
            logger.error(
                f"[{request_id}] {request.method} {request.url.path} - "
                f"异常 ({duration:.2f}s): {str(e)}",
                extra={"request_id": request_id, "error": str(e)},
            )
            raise


def configure_cors(app: FastAPI) -> None:
    """
    配置 CORS 中间件

    Args:
        app: FastAPI 应用实例
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境应配置具体的域名白名单
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time"],
    )
    logger.info("CORS 中间件已配置")


def configure_exception_handlers(app: FastAPI) -> None:
    """
    配置异常处理器

    Args:
        app: FastAPI 应用实例
    """

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        """处理请求参数验证错误"""
        logger.warning(
            f"参数验证失败: {request.method} {request.url.path}",
            extra={"errors": exc.errors()},
        )

        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "error_code": "VALIDATION_ERROR",
                "error_message": "请求参数验证失败",
                "detail": exc.errors(),
                "timestamp": datetime.now().isoformat(),
            },
        )

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        """处理值错误"""
        logger.warning(f"值错误: {str(exc)}")

        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "error_code": "INVALID_PARAMETER",
                "error_message": str(exc),
                "timestamp": datetime.now().isoformat(),
            },
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """处理通用异常"""
        # 记录详细的错误堆栈
        error_trace = traceback.format_exc()
        logger.error(
            f"未处理的异常: {type(exc).__name__}: {str(exc)}",
            extra={"traceback": error_trace},
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "服务器内部错误",
                "detail": {"type": type(exc).__name__, "message": str(exc)},
                "timestamp": datetime.now().isoformat(),
            },
        )

    logger.info("异常处理器已配置")


def configure_middleware(app: FastAPI) -> None:
    """
    配置所有中间件

    Args:
        app: FastAPI 应用实例
    """
    # 1. CORS
    configure_cors(app)

    # 2. 日志中间件
    app.add_middleware(LoggingMiddleware)
    logger.info("日志中间件已配置")

    # 3. 异常处理
    configure_exception_handlers(app)


__all__ = [
    "configure_middleware",
    "configure_cors",
    "configure_exception_handlers",
    "LoggingMiddleware",
]
