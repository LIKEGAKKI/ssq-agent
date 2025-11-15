"""
提示词构建器

负责将历史数据和分析结果组织成高质量的 LLM 提示词。
包含多个子模块，分别构建提示词的不同部分。
"""

import json

from src.core.strategy import get_strategy_config
from src.data.models.analysis import AnalysisReport
from src.data.models.basic import SSQDrawing
from src.data.models.prediction import PredictionStrategy


class PromptBuilder:
    """提示词构建器"""

    def __init__(self) -> None:
        """初始化提示词构建器"""
        pass

    def build_prediction_prompt(
        self,
        drawings: list[SSQDrawing],
        analysis: AnalysisReport,
        strategy: PredictionStrategy,
        count: int = 1,
    ) -> str:
        """
        构建完整的预测提示词

        Args:
            drawings: 历史开奖数据（最近 N 期）
            analysis: 数据分析报告
            strategy: 预测策略
            count: 预测组数

        Returns:
            str: 完整的提示词
        """
        strategy_config = get_strategy_config(strategy)

        # 1. 系统角色定义
        system_prompt = self._build_system_prompt()

        # 2. 双色球规则说明
        rules_prompt = self._build_rules_prompt()

        # 3. 历史数据展示（最近 30 期）
        history_prompt = self._build_history_prompt(drawings[-30:])

        # 4. 统计分析报告
        analysis_prompt = self._build_analysis_prompt(analysis, strategy_config)

        # 5. 预测策略指导
        strategy_prompt = self._build_strategy_prompt(strategy, strategy_config)

        # 6. 输出格式约束
        format_prompt = self._build_format_prompt(count)

        # 7. 思维链引导
        thinking_prompt = self._build_thinking_prompt()

        # 组合所有部分
        full_prompt = f"""{system_prompt}

{rules_prompt}

{history_prompt}

{analysis_prompt}

{strategy_prompt}

{format_prompt}

{thinking_prompt}
"""
        return full_prompt

    def _build_system_prompt(self) -> str:
        """构建系统角色定义"""
        return """你是一位专业的双色球数据分析专家，精通概率论和统计学。你的任务是基于历史开奖数据和统计分析，运用数据驱动的方法生成合理的号码预测。"""

    def _build_rules_prompt(self) -> str:
        """构建双色球规则说明"""
        return """## 双色球规则

双色球由 6 个红球和 1 个蓝球组成：
- 红球：从 1-33 中选择 6 个不重复的号码，顺序无关
- 蓝球：从 1-16 中选择 1 个号码
- 约束条件：
  - 红球必须 6 个，范围 1-33，不能重复
  - 蓝球必须 1 个，范围 1-16
  - 红球通常以升序展示"""

    def _build_history_prompt(self, drawings: list[SSQDrawing]) -> str:
        """
        构建历史数据展示

        Args:
            drawings: 历史开奖数据（建议最近 30 期）

        Returns:
            str: 历史数据部分的提示词
        """
        history_data = []
        for drawing in drawings:
            history_data.append(
                {
                    "period": drawing.period,
                    "date": drawing.draw_date.strftime("%Y-%m-%d"),
                    "red_balls": drawing.numbers.red_balls,
                    "blue_ball": drawing.numbers.blue_ball,
                }
            )

        history_json = json.dumps(history_data, ensure_ascii=False, indent=2)
        return f"""## 历史开奖数据（最近 {len(drawings)} 期）

{history_json}"""

    def _build_analysis_prompt(
        self, analysis: AnalysisReport, strategy_config
    ) -> str:
        """
        构建统计分析报告

        Args:
            analysis: 分析报告
            strategy_config: 策略配置

        Returns:
            str: 分析报告部分的提示词
        """
        # 频率分析
        freq = analysis.frequency
        hot_numbers_str = ", ".join(map(str, freq.hot_red_balls[:10]))
        cold_numbers_str = ", ".join(map(str, freq.cold_red_balls[:10]))

        # 奇偶比分析
        odd_even = analysis.odd_even
        common_ratios = sorted(
            [
                (stat.ratio, stat.count)
                for stat in odd_even.ratio_distribution[:3]
            ],
            key=lambda x: x[1],
            reverse=True,
        )
        ratios_str = ", ".join([f"{ratio}({count}次)" for ratio, count in common_ratios])

        # 和值分析
        sum_val = analysis.sum_value

        # 区间分析
        zone = analysis.zone

        # 遗漏值分析
        missing = analysis.missing
        high_missing_red = sorted(
            [
                (info.ball, info.missing_count)
                for info in missing.red_ball_missing[:5]
            ],
            key=lambda x: x[1],
            reverse=True,
        )
        missing_str = ", ".join([f"{ball}({count}期)" for ball, count in high_missing_red])

        prompt = f"""## 统计分析报告（最近 {analysis.analysis_period} 期）

### 频率分析
- 热门红球（前10）: {hot_numbers_str}
- 冷门红球（后10）: {cold_numbers_str}

### 奇偶比分析
- 最常见的奇偶比: {ratios_str}
- 奇数平均个数: {odd_even.avg_odd_count:.1f}
- 偶数平均个数: {odd_even.avg_even_count:.1f}

### 和值分析
- 和值范围: {sum_val.min_sum} - {sum_val.max_sum}
- 平均和值: {sum_val.avg_sum:.1f}
- 建议和值范围: {sum_val.recommended_range[0]} - {sum_val.recommended_range[1]}

### 区间分析（1-11区 / 12-22区 / 23-33区）
- 最常见区间分布: {zone.most_common_distribution}
- 各区间平均号码数: {zone.avg_zone1_count:.1f} / {zone.avg_zone2_count:.1f} / {zone.avg_zone3_count:.1f}

### 遗漏值分析
- 高遗漏红球（前5）: {missing_str}
"""
        return prompt

    def _build_strategy_prompt(
        self, strategy: PredictionStrategy, config
    ) -> str:
        """
        构建预测策略指导

        Args:
            strategy: 预测策略
            config: 策略配置

        Returns:
            str: 策略指导部分的提示词
        """
        if strategy == PredictionStrategy.CONSERVATIVE:
            return f"""## 预测策略：{config.name}

{config.description}

策略要点：
- 优先考虑热门号码（出现频率高的号码）
- 参考最常见的奇偶比和区间分布
- 选择接近平均和值的组合
- 避免过于极端的号码组合"""

        elif strategy == PredictionStrategy.AGGRESSIVE:
            return f"""## 预测策略：{config.name}

{config.description}

策略要点：
- 大胆选择冷门号码（出现频率低的号码）
- 关注高遗漏值的号码
- 可以尝试非常规的奇偶比和区间分布
- 寻找突破历史规律的可能性"""

        else:  # BALANCED
            return f"""## 预测策略：{config.name}

{config.description}

策略要点：
- 同时考虑热门和冷门号码
- 平衡奇偶比和区间分布
- 和值保持在合理范围内
- 综合历史规律和创新可能性"""

    def _build_format_prompt(self, count: int) -> str:
        """
        构建输出格式约束

        Args:
            count: 预测组数

        Returns:
            str: 格式约束部分的提示词
        """
        return f"""## 输出格式要求

请严格按照以下 JSON 格式输出 {count} 组预测结果：

```json
{{
  "predictions": [
    {{
      "red_balls": [1, 5, 12, 23, 28, 33],
      "blue_ball": 8,
      "reasoning": "基于最近30期数据分析，选择热号1、5、12和冷号28、33，奇偶比3:3，区间分布均衡，和值102符合推荐范围。"
    }}
    // ... 更多预测组（共 {count} 组）
  ]
}}
```

重要约束：
- 必须输出有效的 JSON 格式
- 每组预测包含 red_balls（6个）、blue_ball（1个）、reasoning（推理说明）
- 红球必须升序排列，范围 1-33，不能重复
- 蓝球范围 1-16
- reasoning 简要说明选号理由（50-100字）"""

    def _build_thinking_prompt(self) -> str:
        """构建思维链引导"""
        return """## 分析步骤

请按以下步骤进行分析和预测：

1. **数据观察**：分析历史数据的整体趋势和特点
2. **指标评估**：综合考虑频率、奇偶比、和值、区间、遗漏值等指标
3. **策略应用**：根据指定的预测策略调整选号倾向
4. **号码生成**：生成符合约束条件的号码组合
5. **合理性验证**：检查生成的号码是否符合统计规律和策略要求

现在开始生成预测，请直接输出 JSON 格式的结果。"""


__all__ = ["PromptBuilder"]
