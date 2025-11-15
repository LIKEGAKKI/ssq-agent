"""
预测接口路由

提供预测相关的 API 接口:
- POST /predict - 单次预测
- POST /predict/batch - 批量预测
- GET /predict/strategies - 获取可用策略列表
"""

from datetime import datetime

from fastapi import APIRouter, Body, Depends, HTTPException, status
from pydantic import BaseModel, Field

from src.api.dependencies import get_predictor
from src.core.predictor import SSQPredictor
from src.core.strategy import STRATEGY_CONFIGS
from src.data.models.prediction import PredictionStrategy
from src.utils.logger import get_logger

# 创建路由
router = APIRouter(prefix="/predict", tags=["预测"])

# 模块日志
logger = get_logger("api.routes.predict", "api")


# 请求体模型
class BatchPredictRequest(BaseModel):
    """批量预测请求体"""

    count: int = Field(..., ge=1, le=20, description="生成号码组数，范围 1-20")
    strategy: PredictionStrategy = Field(
        default=PredictionStrategy.BALANCED, description="预测策略"
    )


@router.post("/single")
async def predict_single(
    strategy: PredictionStrategy = PredictionStrategy.BALANCED,
    target_period: str | None = None,
    include_reasoning: bool = False,
    predictor: SSQPredictor = Depends(get_predictor),
):
    """
    单次预测接口

    Args:
        strategy: 预测策略 (conservative/aggressive/balanced)
        target_period: 目标期号（可选）
        include_reasoning: 是否包含推理过程
        predictor: 预测器实例（依赖注入）

    Returns:
        dict: 预测结果
    """
    try:
        logger.info(
            f"收到单次预测请求: strategy={strategy.value}, "
            f"target_period={target_period}, include_reasoning={include_reasoning}"
        )

        # 执行预测
        result = await predictor.predict_single(strategy=strategy)

        # 构造响应
        response_data = {
            "prediction_id": result["prediction_id"],
            "red_balls": result["red_balls"],
            "blue_ball": result["blue_ball"],
            "strategy": result["strategy"],
            "confidence": result["confidence"],
            "created_at": result["generated_at"].isoformat(),
            "target_period": target_period or "下一期",
            "model_used": result["model_used"],
        }

        # 如果需要推理过程，添加推理信息
        if include_reasoning:
            response_data["reasoning"] = result.get("reasoning", "")
            response_data["analysis_basis"] = {
                "model": result["model_used"],
                "token_usage": result["token_usage"],
            }

        return {
            "success": True,
            "data": response_data,
            "message": "预测成功",
            "timestamp": datetime.now().isoformat(),
        }

    except ValueError as e:
        logger.error(f"预测参数错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error_code": "INVALID_PARAMETER",
                "error_message": str(e),
                "timestamp": datetime.now().isoformat(),
            },
        )
    except Exception as e:
        logger.error(f"预测失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "success": False,
                "error_code": "LLM_API_ERROR",
                "error_message": "LLM API 调用失败",
                "detail": {"reason": str(e)},
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.post("/batch")
async def predict_batch(
    request: BatchPredictRequest = Body(...),
    predictor: SSQPredictor = Depends(get_predictor),
):
    """
    批量预测接口

    Args:
        request: 批量预测请求体
            - count: 生成号码组数 (1-20)
            - strategy: 预测策略 (conservative/aggressive/balanced)
        predictor: 预测器实例（依赖注入）

    Returns:
        dict: 批量预测结果
    """
    try:
        logger.info(
            f"收到批量预测请求: count={request.count}, strategy={request.strategy.value}"
        )

        # 执行批量预测
        results = await predictor.predict_batch(
            count=request.count, strategy=request.strategy
        )

        # 构造响应
        predictions = []
        for result in results:
            predictions.append(
                {
                    "prediction_id": result["prediction_id"],
                    "red_balls": result["red_balls"],
                    "blue_ball": result["blue_ball"],
                    "strategy": result["strategy"],
                    "confidence": result["confidence"],
                    "created_at": result["generated_at"].isoformat(),
                }
            )

        return {
            "success": True,
            "data": {"results": predictions, "total_count": len(predictions)},
            "message": "批量预测成功",
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        logger.error(f"批量预测失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "success": False,
                "error_code": "LLM_API_ERROR",
                "error_message": "LLM API 调用失败",
                "detail": {"reason": str(e)},
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.get("/strategies")
async def get_strategies():
    """
    获取可用策略列表

    Returns:
        dict: 策略列表
    """
    try:
        logger.info("收到获取策略列表请求")

        strategies = []
        for strategy_name, config in STRATEGY_CONFIGS.items():
            strategies.append(
                {
                    "name": strategy_name.value,
                    "display_name": config.name,
                    "description": config.description,
                }
            )

        return {
            "success": True,
            "data": {
                "strategies": strategies,
                "default_strategy": PredictionStrategy.BALANCED.value,
            },
            "message": "获取成功",
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        logger.error(f"获取策略列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "获取策略列表失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


__all__ = ["router"]
