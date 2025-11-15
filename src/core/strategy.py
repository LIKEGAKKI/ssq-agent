"""
预测策略定义和配置

定义不同的预测策略及其参数配置，用于指导 LLM 生成预测结果。
每种策略对应不同的选号倾向和 LLM 温度参数。
"""

from dataclasses import dataclass

from src.data.models.prediction import PredictionStrategy


@dataclass
class StrategyConfig:
    """策略配置参数"""

    name: str  # 策略名称
    description: str  # 策略描述
    temperature: float  # LLM 温度参数（控制随机性）
    focus_hot_numbers: bool  # 是否关注热号
    focus_cold_numbers: bool  # 是否关注冷号
    focus_missing_numbers: bool  # 是否关注遗漏号
    prefer_balanced_odd_even: bool  # 是否偏好奇偶平衡
    prefer_balanced_zones: bool  # 是否偏好区间平衡


# 预设策略配置字典
STRATEGY_CONFIGS: dict[PredictionStrategy, StrategyConfig] = {
    PredictionStrategy.CONSERVATIVE: StrategyConfig(
        name="保守型",
        description="更关注高频号码和历史规律，倾向选择热号和常见组合",
        temperature=0.5,  # 较低的温度，更确定的选择
        focus_hot_numbers=True,
        focus_cold_numbers=False,
        focus_missing_numbers=False,
        prefer_balanced_odd_even=True,
        prefer_balanced_zones=True,
    ),
    PredictionStrategy.AGGRESSIVE: StrategyConfig(
        name="激进型",
        description="鼓励选择冷门号码和突破常规，尝试低频号和遗漏号",
        temperature=0.9,  # 较高的温度，更多样化的选择
        focus_hot_numbers=False,
        focus_cold_numbers=True,
        focus_missing_numbers=True,
        prefer_balanced_odd_even=False,
        prefer_balanced_zones=False,
    ),
    PredictionStrategy.BALANCED: StrategyConfig(
        name="均衡型",
        description="综合考虑各种因素，平衡热号和冷号，注重整体分布",
        temperature=0.7,  # 中等温度
        focus_hot_numbers=True,
        focus_cold_numbers=True,
        focus_missing_numbers=True,
        prefer_balanced_odd_even=True,
        prefer_balanced_zones=True,
    ),
}


def get_strategy_config(strategy: PredictionStrategy) -> StrategyConfig:
    """
    获取策略配置

    Args:
        strategy: 预测策略

    Returns:
        StrategyConfig: 策略配置对象

    Raises:
        KeyError: 如果策略不存在
    """
    return STRATEGY_CONFIGS[strategy]


__all__ = ["StrategyConfig", "STRATEGY_CONFIGS", "get_strategy_config"]
