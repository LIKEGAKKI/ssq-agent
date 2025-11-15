"""
API 接口数据模型

包含 API 请求和响应的模型：
- 请求模型: PredictRequest, BatchPredictRequest, AnalysisRequest
- 响应模型: PredictResponse, BatchPredictResponse, AnalysisResponse, ErrorResponse
"""

from typing import TYPE_CHECKING

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from .analysis import AnalysisReport
    from .prediction import DetailedPredictionResult, PredictionResult, PredictionStrategy


# ==================== 请求模型 ====================


class PredictRequest(BaseModel):
    """预测请求"""

    strategy: "PredictionStrategy" = Field(
        default="balanced",
        description="预测策略: conservative/aggressive/balanced",
    )

    target_period: str | None = Field(
        default=None,
        description="目标期号（可选，用于预测特定期）",
    )

    include_reasoning: bool = Field(
        default=False,
        description="是否包含推理过程",
    )


class BatchPredictRequest(BaseModel):
    """批量预测请求"""

    count: int = Field(
        ...,
        description="生成号码组数",
        ge=1,
        le=20,
    )

    strategy: "PredictionStrategy" = Field(
        default="balanced",
        description="预测策略: conservative/aggressive/balanced",
    )


class AnalysisRequest(BaseModel):
    """分析请求"""

    period: int = Field(
        default=100,
        description="分析周期（最近N期）",
        ge=10,
        le=1000,
    )

    analysis_types: list[str] = Field(
        default_factory=lambda: ["all"],
        description="分析类型：frequency/odd_even/sum_value/zone/missing/all",
    )


# ==================== 响应模型 ====================


class PredictResponse(BaseModel):
    """预测响应"""

    success: bool = Field(..., description="是否成功")
    result: "PredictionResult | DetailedPredictionResult" = Field(
        ..., description="预测结果"
    )
    message: str = Field(default="", description="提示信息")


class BatchPredictResponse(BaseModel):
    """批量预测响应"""

    success: bool = Field(..., description="是否成功")
    results: list["PredictionResult"] = Field(..., description="预测结果列表")
    total_count: int = Field(..., description="生成总数")
    message: str = Field(default="", description="提示信息")


class AnalysisResponse(BaseModel):
    """分析响应"""

    success: bool = Field(..., description="是否成功")
    report: "AnalysisReport" = Field(..., description="分析报告")
    message: str = Field(default="", description="提示信息")


class ErrorResponse(BaseModel):
    """错误响应"""

    success: bool = Field(default=False, description="是否成功")
    error_code: str = Field(..., description="错误码")
    error_message: str = Field(..., description="错误信息")
    detail: dict | None = Field(default=None, description="详细信息")


__all__ = [
    "PredictRequest",
    "BatchPredictRequest",
    "AnalysisRequest",
    "PredictResponse",
    "BatchPredictResponse",
    "AnalysisResponse",
    "ErrorResponse",
]
