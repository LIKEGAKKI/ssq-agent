"""
日志系统配置模块

使用 loguru 提供统一的日志管理功能：
- 支持按日轮转
- 支持按模块分文件记录
- 自动创建日志目录
- 统一的日志格式
"""

import sys
from pathlib import Path
from typing import Optional

from loguru import logger


# 默认日志目录
DEFAULT_LOG_DIR = Path("logs")

# 日志格式
LOG_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
    "<level>{message}</level>"
)


def setup_logger(
    log_dir: Optional[Path] = None,
    level: str = "INFO",
    console_output: bool = True,
) -> None:
    """
    初始化日志系统

    Args:
        log_dir: 日志目录路径，默认为 logs/
        level: 日志级别，可选：DEBUG, INFO, WARNING, ERROR, CRITICAL
        console_output: 是否输出到控制台
    """
    # 移除默认的日志处理器
    logger.remove()

    # 确定日志目录
    if log_dir is None:
        log_dir = DEFAULT_LOG_DIR

    # 创建日志目录
    log_dir.mkdir(parents=True, exist_ok=True)

    # 添加控制台输出
    if console_output:
        logger.add(
            sys.stdout,
            format=LOG_FORMAT,
            level=level,
            colorize=True,
        )

    # 添加主应用日志文件（所有日志）
    logger.add(
        log_dir / "app.log",
        format=LOG_FORMAT,
        level=level,
        rotation="00:00",  # 每天午夜轮转
        retention="30 days",  # 保留30天
        compression="zip",  # 压缩旧日志
        encoding="utf-8",
    )

    # 添加错误日志文件（仅记录错误）
    logger.add(
        log_dir / "error.log",
        format=LOG_FORMAT,
        level="ERROR",
        rotation="100 MB",  # 文件达到100MB时轮转
        retention="60 days",  # 保留60天
        compression="zip",
        encoding="utf-8",
    )

    logger.info(f"日志系统初始化完成，日志目录: {log_dir.absolute()}")
    logger.info(f"日志级别: {level}")


def get_logger(module_name: str, log_file: Optional[str] = None) -> "logger":
    """
    获取模块专用日志记录器

    Args:
        module_name: 模块名称
        log_file: 可选的专用日志文件名（不含扩展名）

    Returns:
        logger: 绑定了模块名的日志记录器

    示例:
        >>> crawler_logger = get_logger("crawler", "crawler")
        >>> crawler_logger.info("开始爬取数据")
    """
    # 绑定模块名
    module_logger = logger.bind(name=module_name)

    # 如果指定了专用日志文件，添加文件处理器
    if log_file:
        log_dir = DEFAULT_LOG_DIR
        log_dir.mkdir(parents=True, exist_ok=True)

        logger.add(
            log_dir / f"{log_file}.log",
            format=LOG_FORMAT,
            level="DEBUG",
            rotation="00:00",
            retention="30 days",
            compression="zip",
            encoding="utf-8",
            filter=lambda record: record["extra"].get("name") == module_name,
        )

    return module_logger


# 导出全局日志对象
__all__ = ["logger", "setup_logger", "get_logger"]
