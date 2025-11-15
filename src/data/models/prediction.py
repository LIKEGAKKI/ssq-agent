"""
预测数据模型

包含预测相关的模型：
- PredictionStrategy: 预测策略枚举
- PredictionResult: 预测结果
- DetailedPredictionResult: 详细预测结果（含推理）
- PredictionAccuracy: 预测准确度
- PredictionRecord: 预测记录（持久化）
"""

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, Field

# 使用完整导入而不是 TYPE_CHECKING，避免 Pydantic 验证问题
from src.data.models.basic import SSQDrawing, SSQNumbers


class PredictionStrategy(str, Enum):
    """预测策略类型"""

    CONSERVATIVE = "conservative"  # 保守型：倾向高频号码
    AGGRESSIVE = "aggressive"  # 激进型：倾向低频号码
    BALANCED = "balanced"  # 均衡型：综合考虑

    @property
    def display_name(self) -> str:
        """显示名称"""
        names = {
            self.CONSERVATIVE: "保守型",
            self.AGGRESSIVE: "激进型",
            self.BALANCED: "均衡型",
        }
        return names[self]

    @property
    def description(self) -> str:
        """策略描述"""
        descriptions = {
            self.CONSERVATIVE: "更关注高频号码和历史规律，适合稳健型玩家",
            self.AGGRESSIVE: "鼓励选择冷门号码和突破常规，适合冒险型玩家",
            self.BALANCED: "综合考虑各种因素，兼顾热号和冷号，适合大多数玩家",
        }
        return descriptions[self]


class PredictionResult(BaseModel):
    """预测结果（基础版）"""

    prediction_id: str = Field(
        default_factory=lambda: datetime.now().strftime("%Y%m%d%H%M%S%f"),
        description="预测ID（唯一标识）",
    )

    numbers: SSQNumbers = Field(
        ...,
        description="预测号码",
    )

    strategy: PredictionStrategy = Field(
        ...,
        description="使用的预测策略",
    )

    confidence: float = Field(
        default=0.5,
        description="置信度（0-1），模型自评",
        ge=0.0,
        le=1.0,
    )

    created_at: datetime = Field(
        default_factory=datetime.now,
        description="预测时间",
    )

    target_period: str | None = Field(
        default=None,
        description="目标期号（预测哪一期）",
    )


class DetailedPredictionResult(PredictionResult):
    """详细预测结果（包含推理过程）"""

    reasoning: str = Field(
        ...,
        description="推理过程（LLM 生成的分析说明）",
    )

    analysis_basis: dict[str, str] = Field(
        default_factory=dict,
        description="分析依据（如：频率、奇偶比、和值等）",
    )

    alternative_numbers: list[SSQNumbers] = Field(
        default_factory=list,
        description="备选号码组合（可选）",
    )


class PredictionAccuracy(BaseModel):
    """预测准确度"""

    red_ball_matches: int = Field(
        ...,
        description="红球命中个数（0-6）",
        ge=0,
        le=6,
    )

    blue_ball_match: bool = Field(
        ...,
        description="蓝球是否命中",
    )

    prize_level: int | None = Field(
        default=None,
        description="中奖等级（1-6等奖，None表示未中奖）",
        ge=1,
        le=6,
    )

    @property
    def is_winning(self) -> bool:
        """是否中奖"""
        return self.prize_level is not None

    @classmethod
    def calculate(
        cls, prediction: SSQNumbers, actual: SSQNumbers
    ) -> "PredictionAccuracy":
        """计算预测准确度"""
        # 红球命中数
        predicted_reds = set(prediction.red_balls)
        actual_reds = set(actual.red_balls)
        red_matches = len(predicted_reds & actual_reds)

        # 蓝球命中
        blue_match = prediction.blue_ball == actual.blue_ball

        # 判断中奖等级
        prize_level = None
        if red_matches == 6 and blue_match:
            prize_level = 1  # 一等奖
        elif red_matches == 6:
            prize_level = 2  # 二等奖
        elif red_matches == 5 and blue_match:
            prize_level = 3  # 三等奖
        elif red_matches == 5 or (red_matches == 4 and blue_match):
            prize_level = 4  # 四等奖
        elif red_matches == 4 or (red_matches == 3 and blue_match):
            prize_level = 5  # 五等奖
        elif blue_match:
            prize_level = 6  # 六等奖

        return cls(
            red_ball_matches=red_matches,
            blue_ball_match=blue_match,
            prize_level=prize_level,
        )


class PredictionRecord(BaseModel):
    """预测记录（持久化到数据库/文件）"""

    record_id: str = Field(
        ...,
        description="记录ID（唯一）",
    )

    prediction: PredictionResult = Field(
        ...,
        description="预测结果",
    )

    target_period: str = Field(
        ...,
        description="目标期号",
    )

    llm_provider: str = Field(
        ...,
        description="使用的LLM供应商（zhipu/qwen/wenxin）",
    )

    llm_model: str = Field(
        ...,
        description="使用的LLM模型（如：GLM-4-Flash）",
    )

    token_usage: int = Field(
        default=0,
        description="Token使用量",
        ge=0,
    )

    actual_drawing: SSQDrawing | None = Field(
        default=None,
        description="实际开奖结果（开奖后填入）",
    )

    accuracy: PredictionAccuracy | None = Field(
        default=None,
        description="准确度评估（开奖后计算）",
    )

    created_at: datetime = Field(
        default_factory=datetime.now,
        description="记录创建时间",
    )

    updated_at: datetime = Field(
        default_factory=datetime.now,
        description="记录更新时间",
    )

    def update_with_actual_result(self, drawing: SSQDrawing) -> None:
        """更新实际开奖结果并计算准确度"""
        self.actual_drawing = drawing
        self.accuracy = PredictionAccuracy.calculate(
            prediction=self.prediction.numbers,
            actual=drawing.numbers,
        )
        self.updated_at = datetime.now()


__all__ = [
    "PredictionStrategy",
    "PredictionResult",
    "DetailedPredictionResult",
    "PredictionAccuracy",
    "PredictionRecord",
]
