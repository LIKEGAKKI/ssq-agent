"""
预测引擎

整合所有组件，实现完整的预测流程：
1. 加载历史数据
2. 执行数据分析
3. 构建提示词
4. 调用 LLM
5. 验证和解析结果
6. 返回预测结果
"""

import uuid
from datetime import datetime

from src.core.analyzer import SSQAnalyzer
from src.core.prompt_builder import PromptBuilder
from src.core.strategy import get_strategy_config
from src.core.validator import PredictionValidator
from src.data.models.basic import SSQNumbers
from src.data.models.llm import ChatMessage, MessageRole
from src.data.models.prediction import PredictionStrategy
from src.data.storage import SSQStorage
from src.llm.client import LLMClient
from src.utils.logger import get_logger


class SSQPredictor:
    """双色球预测引擎"""

    def __init__(
        self,
        storage: SSQStorage | None = None,
        analyzer: SSQAnalyzer | None = None,
        llm_client: LLMClient | None = None,
    ) -> None:
        """
        初始化预测引擎

        Args:
            storage: 数据存储管理器（默认创建新实例）
            analyzer: 数据分析器（默认创建新实例）
            llm_client: LLM 客户端（默认创建新实例）
        """
        self.storage = storage or SSQStorage()
        self.analyzer = analyzer or SSQAnalyzer()
        self.llm_client = llm_client or LLMClient()
        self.prompt_builder = PromptBuilder()
        self.validator = PredictionValidator()
        self.logger = get_logger("predictor")

    async def predict_single(
        self,
        strategy: PredictionStrategy = PredictionStrategy.BALANCED,
        reference_periods: int = 100,
    ) -> dict:
        """
        单次预测（1组号码）

        Args:
            strategy: 预测策略
            reference_periods: 参考期数

        Returns:
            dict: 预测结果，格式：
                {
                    "prediction_id": "...",
                    "generated_at": datetime,
                    "red_balls": [1, 5, 12, 23, 28, 33],
                    "blue_ball": 8,
                    "reasoning": "...",
                    "strategy": "balanced",
                    "confidence": 0.75,
                    "model_used": "glm-4-flash",
                    "token_usage": {...}
                }
        """
        result = await self._predict_internal(strategy, reference_periods, count=1)
        return result["predictions"][0]

    async def predict_batch(
        self,
        count: int,
        strategy: PredictionStrategy = PredictionStrategy.BALANCED,
        reference_periods: int = 100,
    ) -> list[dict]:
        """
        批量预测（多组号码）

        Args:
            count: 预测组数
            strategy: 预测策略
            reference_periods: 参考期数

        Returns:
            list[dict]: 预测结果列表
        """
        result = await self._predict_internal(strategy, reference_periods, count)
        return result["predictions"]

    async def _predict_internal(
        self,
        strategy: PredictionStrategy,
        reference_periods: int,
        count: int,
    ) -> dict:
        """
        内部预测方法

        Args:
            strategy: 预测策略
            reference_periods: 参考期数
            count: 预测组数

        Returns:
            dict: 包含所有预测结果的字典

        Raises:
            ValueError: 参数错误或数据不足
            Exception: 预测过程中的其他错误
        """
        self.logger.info(
            f"开始预测: strategy={strategy.value}, periods={reference_periods}, count={count}"
        )

        try:
            # 1. 加载历史数据
            self.logger.info("加载历史数据...")
            drawings = await self.storage.get_latest_drawings(limit=reference_periods)
            if len(drawings) < 30:
                raise ValueError(
                    f"历史数据不足，需要至少 30 期，当前只有 {len(drawings)} 期"
                )

            # 2. 数据分析
            self.logger.info("执行数据分析...")
            analysis = await self.analyzer.generate_report(
                drawings, period=reference_periods
            )

            # 3. 构建提示词
            self.logger.info("构建提示词...")
            prompt = self.prompt_builder.build_prediction_prompt(
                drawings=drawings,
                analysis=analysis,
                strategy=strategy,
                count=count,
            )

            # 4. 调用 LLM
            strategy_config = get_strategy_config(strategy)
            self.logger.info(
                f"调用 LLM (temperature={strategy_config.temperature})..."
            )

            messages = [ChatMessage(role=MessageRole.USER, content=prompt)]
            llm_response = await self.llm_client.chat_completion(
                messages=messages,
                temperature=strategy_config.temperature,
            )

            # 5. 解析和验证结果
            self.logger.info("验证预测结果...")
            validated_data = self.validator.validate_and_parse(llm_response.content)

            # 6. 构造返回结果
            prediction_id = str(uuid.uuid4())
            generated_at = datetime.now()

            # 为每组预测添加元数据
            predictions = []
            for pred_data in validated_data["predictions"]:
                predictions.append(
                    {
                        "prediction_id": str(uuid.uuid4()),
                        "generated_at": generated_at,
                        "red_balls": pred_data["red_balls"],
                        "blue_ball": pred_data["blue_ball"],
                        "reasoning": pred_data["reasoning"],
                        "strategy": strategy.value,
                        "confidence": 0.75,  # 可以根据模型输出调整
                        "model_used": llm_response.model,
                        "token_usage": {
                            "prompt_tokens": llm_response.usage.prompt_tokens,
                            "completion_tokens": llm_response.usage.completion_tokens,
                            "total_tokens": llm_response.usage.total_tokens,
                        },
                    }
                )

            self.logger.info(
                f"预测成功: batch_id={prediction_id}, count={len(predictions)}"
            )

            return {
                "batch_id": prediction_id,
                "generated_at": generated_at,
                "predictions": predictions,
                "strategy": strategy.value,
                "reference_periods": reference_periods,
                "model_used": llm_response.model,
                "total_token_usage": {
                    "prompt_tokens": llm_response.usage.prompt_tokens,
                    "completion_tokens": llm_response.usage.completion_tokens,
                    "total_tokens": llm_response.usage.total_tokens,
                },
            }

        except Exception as e:
            self.logger.error(f"预测失败: {e}")
            raise

    async def save_prediction_record(self, prediction: dict) -> None:
        """
        保存预测记录到文件

        Args:
            prediction: 预测结果字典
        """
        # TODO: 实现保存到 PredictionStorage 的逻辑
        self.logger.info(f"保存预测记录: {prediction['prediction_id']}")


__all__ = ["SSQPredictor"]
