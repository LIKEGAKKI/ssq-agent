"""
API 依赖注入

提供各种依赖项:
- 数据库连接
- 存储实例
- 分析器实例
- 预测器实例
- LLM 客户端实例
"""

from functools import lru_cache

from fastapi import Depends

from src.core.analyzer import SSQAnalyzer
from src.core.predictor import SSQPredictor
from src.data.storage import PredictionStorage, SSQStorage
from src.llm.client import LLMClient
from src.utils.logger import get_logger

# 模块日志
logger = get_logger("api.dependencies", "api")


# ==================== 存储依赖 ====================


@lru_cache()
def get_ssq_storage() -> SSQStorage:
    """
    获取双色球开奖数据存储实例（单例）

    Returns:
        SSQStorage: 存储实例
    """
    return SSQStorage()


@lru_cache()
def get_prediction_storage() -> PredictionStorage:
    """
    获取预测记录存储实例（单例）

    Returns:
        PredictionStorage: 存储实例
    """
    return PredictionStorage()


# ==================== 分析器依赖 ====================


@lru_cache()
def get_analyzer() -> SSQAnalyzer:
    """
    获取分析器实例（单例）

    Returns:
        SSQAnalyzer: 分析器实例
    """
    return SSQAnalyzer()


# ==================== LLM 客户端依赖 ====================


@lru_cache()
def get_llm_client() -> LLMClient:
    """
    获取 LLM 客户端实例（单例）

    Returns:
        LLMClient: LLM 客户端实例
    """
    return LLMClient()


# ==================== 预测器依赖 ====================


def get_predictor(
    storage: SSQStorage = Depends(get_ssq_storage),
    analyzer: SSQAnalyzer = Depends(get_analyzer),
    llm_client: LLMClient = Depends(get_llm_client),
) -> SSQPredictor:
    """
    获取预测器实例（依赖注入）

    Args:
        storage: 数据存储实例
        analyzer: 分析器实例
        llm_client: LLM 客户端实例

    Returns:
        SSQPredictor: 预测器实例
    """
    return SSQPredictor(storage=storage, analyzer=analyzer, llm_client=llm_client)


__all__ = [
    "get_ssq_storage",
    "get_prediction_storage",
    "get_analyzer",
    "get_llm_client",
    "get_predictor",
]
