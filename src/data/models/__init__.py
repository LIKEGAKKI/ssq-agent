"""数据模型包 - 导出所有数据模型"""

# 基础模型
from .basic import DrawingStatistics, SSQDrawing, SSQNumbers

# 分析模型
from .analysis import (
    AnalysisReport,
    BallFrequency,
    BallMissingInfo,
    FrequencyAnalysis,
    MissingAnalysis,
    OddEvenAnalysis,
    OddEvenRatioStat,
    SumValueAnalysis,
    SumValueRange,
    ZoneAnalysis,
    ZoneDistributionStat,
)

# 预测模型
from .prediction import (
    DetailedPredictionResult,
    PredictionAccuracy,
    PredictionRecord,
    PredictionResult,
    PredictionStrategy,
)

# LLM 模型
from .llm import ChatMessage, LLMResponse, MessageRole, TokenUsage

# API 模型
from .api import (
    AnalysisRequest,
    AnalysisResponse,
    BatchPredictRequest,
    BatchPredictResponse,
    ErrorResponse,
    PredictRequest,
    PredictResponse,
)

__all__ = [
    # 基础模型
    "SSQNumbers",
    "SSQDrawing",
    "DrawingStatistics",
    # 分析模型
    "BallFrequency",
    "FrequencyAnalysis",
    "OddEvenRatioStat",
    "OddEvenAnalysis",
    "SumValueRange",
    "SumValueAnalysis",
    "ZoneDistributionStat",
    "ZoneAnalysis",
    "BallMissingInfo",
    "MissingAnalysis",
    "AnalysisReport",
    # 预测模型
    "PredictionStrategy",
    "PredictionResult",
    "DetailedPredictionResult",
    "PredictionAccuracy",
    "PredictionRecord",
    # LLM 模型
    "MessageRole",
    "ChatMessage",
    "TokenUsage",
    "LLMResponse",
    # API 模型
    "PredictRequest",
    "BatchPredictRequest",
    "AnalysisRequest",
    "PredictResponse",
    "BatchPredictResponse",
    "AnalysisResponse",
    "ErrorResponse",
]
