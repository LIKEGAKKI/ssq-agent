"""
FastAPI 应用主文件

双色球预测系统的 REST API 服务入口
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.api.middleware import configure_middleware
from src.api.routes import analysis, history, predict, records
from src.data.database import init_database
from src.utils.logger import get_logger

# 模块日志
logger = get_logger("app", "api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理

    Args:
        app: FastAPI 应用实例
    """
    # 启动时执行
    logger.info("双色球预测系统 API 服务启动中...")

    # 初始化数据库
    try:
        init_database()
        logger.info("数据库初始化成功")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")

    logger.info("API 服务启动完成")

    yield

    # 关闭时执行
    logger.info("API 服务正在关闭...")


# 创建 FastAPI 应用实例
app = FastAPI(
    title="双色球预测系统 API",
    description=(
        "基于 LLM 的双色球预测系统 REST API\n\n"
        "提供以下功能:\n"
        "- 预测接口: 单次预测、批量预测、策略查询\n"
        "- 分析接口: 频率分析、遗漏分析、奇偶比分析、和值分析、区间分析\n"
        "- 历史数据: 最新数据、分页查询、指定期号查询、数据更新\n"
        "- 记录管理: 预测记录查询、删除、统计"
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# 配置中间件
configure_middleware(app)

# 健康检查接口（需要在静态文件挂载之前注册）
@app.get("/health", tags=["系统"])
async def health_check():
    """
    健康检查接口

    Returns:
        dict: 服务状态
    """
    return {
        "success": True,
        "data": {
            "status": "healthy",
            "version": "0.1.0",
            "service": "双色球预测系统 API",
        },
        "message": "服务正常",
    }


# 注册 API 路由
app.include_router(predict.router, prefix="/api/v1")
app.include_router(analysis.router, prefix="/api/v1")
app.include_router(history.router, prefix="/api/v1")
app.include_router(records.router, prefix="/api/v1")

logger.info("路由注册完成")

# 挂载静态文件（前端构建文件）
# 注意：静态文件挂载必须在最后，否则会覆盖其他路由
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
    logger.info(f"静态文件服务已启用: {static_dir}")
else:
    logger.warning(f"静态文件目录不存在: {static_dir}")


__all__ = ["app"]
