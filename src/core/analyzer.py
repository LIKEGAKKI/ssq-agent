"""
双色球数据分析器

提供多维度数据分析功能：
1. 频率分析：统计红球和蓝球出现频率
2. 奇偶比分析：分析红球奇偶分布
3. 和值分析：分析红球和值分布
4. 区间分析：分析红球三区分布
5. 遗漏值分析：计算号码遗漏期数
6. 综合分析报告：整合所有分析结果
"""

from collections import Counter

import pandas as pd

from src.core.frequency_analyzer import FrequencyAnalyzer
from src.core.missing_analyzer import MissingAnalyzer
from src.data.models.analysis import (
    AnalysisReport,
    FrequencyAnalysis,
    MissingAnalysis,
    OddEvenAnalysis,
    OddEvenRatioStat,
    SumValueAnalysis,
    SumValueRange,
    ZoneAnalysis,
    ZoneDistributionStat,
)
from src.data.models.basic import SSQDrawing
from src.utils.logger import get_logger

# 模块专用日志
logger = get_logger("analyzer", "analyzer")


class SSQAnalyzer:
    """双色球数据分析器"""

    def __init__(self):
        """初始化分析器"""
        self.logger = logger
        self.frequency_analyzer = FrequencyAnalyzer()
        self.missing_analyzer = MissingAnalyzer()

    async def analyze_frequency(
        self, drawings: list[SSQDrawing], period: int = 100
    ) -> FrequencyAnalysis:
        """
        频率分析：统计红球和蓝球的出现频率

        Args:
            drawings: 开奖数据列表
            period: 分析周期

        Returns:
            FrequencyAnalysis: 频率分析结果
        """
        return await self.frequency_analyzer.analyze(drawings, period)

    async def analyze_odd_even(
        self, drawings: list[SSQDrawing]
    ) -> OddEvenAnalysis:
        """
        奇偶比分析：统计红球的奇偶分布

        Args:
            drawings: 开奖数据列表

        Returns:
            OddEvenAnalysis: 奇偶比分析结果
        """
        if not drawings:
            raise ValueError("开奖数据不能为空")

        # 计算每期的奇偶比
        odd_even_ratios = []
        for drawing in drawings:
            odd_count = sum(1 for ball in drawing.numbers.red_balls if ball % 2 == 1)
            even_count = 6 - odd_count
            odd_even_ratios.append((odd_count, even_count))

        # 统计奇偶比分布
        ratio_counter = Counter(odd_even_ratios)
        total_periods = len(drawings)

        # 构造奇偶比统计对象
        ratio_stats = []
        for (odd, even), count in ratio_counter.items():
            freq = count / total_periods if total_periods > 0 else 0.0
            percentage = freq * 100
            ratio_stats.append(
                OddEvenRatioStat(
                    ratio=f"{odd}:{even}",
                    count=count,
                    frequency=freq,
                    percentage=percentage,
                )
            )

        # 按频率降序排序
        ratio_stats.sort(key=lambda x: x.frequency, reverse=True)

        # 计算平均奇偶数
        avg_odd = sum(odd for odd, _ in odd_even_ratios) / total_periods
        avg_even = sum(even for _, even in odd_even_ratios) / total_periods

        # 最常见的奇偶比
        most_common = ratio_stats[0].ratio if ratio_stats else "3:3"

        # 推荐奇偶比（基于概率分布）
        recommendation = most_common

        return OddEvenAnalysis(
            analysis_period=len(drawings),
            ratio_distribution=ratio_stats,
            most_common_ratio=most_common,
            avg_odd_count=avg_odd,
            avg_even_count=avg_even,
            recommendation=recommendation,
        )

    async def analyze_sum_value(
        self, drawings: list[SSQDrawing]
    ) -> SumValueAnalysis:
        """
        和值分析：统计红球和值分布

        Args:
            drawings: 开奖数据列表

        Returns:
            SumValueAnalysis: 和值分析结果
        """
        if not drawings:
            raise ValueError("开奖数据不能为空")

        # 计算每期的和值
        sum_values = [drawing.numbers.calculate_sum() for drawing in drawings]

        # 基本统计
        min_sum = min(sum_values)
        max_sum = max(sum_values)
        avg_sum = sum(sum_values) / len(sum_values)
        median_sum = float(pd.Series(sum_values).median())

        # 定义和值区间（按10分段）
        ranges = [
            (21, 50),
            (51, 70),
            (71, 90),
            (91, 110),
            (111, 130),
            (131, 150),
            (151, 183),
        ]

        # 统计区间分布
        range_stats = []
        total_periods = len(drawings)

        for min_val, max_val in ranges:
            count = sum(1 for s in sum_values if min_val <= s <= max_val)
            freq = count / total_periods if total_periods > 0 else 0.0
            range_stats.append(
                SumValueRange(
                    range_name=f"{min_val}-{max_val}",
                    min_value=min_val,
                    max_value=max_val,
                    count=count,
                    frequency=freq,
                )
            )

        # 找出最常见的区间
        most_common_range = max(range_stats, key=lambda x: x.count)

        # 推荐和值范围（平均值 ± 标准差）
        std_dev = pd.Series(sum_values).std()
        recommended_min = int(avg_sum - std_dev)
        recommended_max = int(avg_sum + std_dev)

        return SumValueAnalysis(
            analysis_period=len(drawings),
            min_sum=min_sum,
            max_sum=max_sum,
            avg_sum=avg_sum,
            median_sum=median_sum,
            range_distribution=range_stats,
            most_common_range=most_common_range.range_name,
            recommended_range=(recommended_min, recommended_max),
        )

    async def analyze_zone(
        self, drawings: list[SSQDrawing]
    ) -> ZoneAnalysis:
        """
        区间分析：统计红球三区分布
        - 第一区: 1-11
        - 第二区: 12-22
        - 第三区: 23-33

        Args:
            drawings: 开奖数据列表

        Returns:
            ZoneAnalysis: 区间分析结果
        """
        if not drawings:
            raise ValueError("开奖数据不能为空")

        # 计算每期的区间分布
        zone_distributions = []
        for drawing in drawings:
            zone1, zone2, zone3 = drawing.numbers.get_zone_distribution()
            zone_distributions.append((zone1, zone2, zone3))

        # 统计区间分布
        distribution_counter = Counter(zone_distributions)
        total_periods = len(drawings)

        # 构造区间分布统计对象
        distribution_stats = []
        for (z1, z2, z3), count in distribution_counter.items():
            freq = count / total_periods if total_periods > 0 else 0.0
            distribution_stats.append(
                ZoneDistributionStat(
                    distribution=f"{z1}:{z2}:{z3}",
                    count=count,
                    frequency=freq,
                )
            )

        # 按频率降序排序
        distribution_stats.sort(key=lambda x: x.frequency, reverse=True)

        # 计算平均区间个数
        avg_zone1 = sum(z1 for z1, _, _ in zone_distributions) / total_periods
        avg_zone2 = sum(z2 for _, z2, _ in zone_distributions) / total_periods
        avg_zone3 = sum(z3 for _, _, z3 in zone_distributions) / total_periods

        # 最常见的区间分布
        most_common = distribution_stats[0].distribution if distribution_stats else "2:2:2"

        # 推荐区间分布
        recommendation = most_common

        return ZoneAnalysis(
            analysis_period=len(drawings),
            distribution_stats=distribution_stats,
            most_common_distribution=most_common,
            avg_zone1_count=avg_zone1,
            avg_zone2_count=avg_zone2,
            avg_zone3_count=avg_zone3,
            recommendation=recommendation,
        )

    async def analyze_missing(
        self, drawings: list[SSQDrawing]
    ) -> MissingAnalysis:
        """
        遗漏值分析：计算号码的遗漏期数

        Args:
            drawings: 开奖数据列表

        Returns:
            MissingAnalysis: 遗漏值分析结果
        """
        return await self.missing_analyzer.analyze(drawings)

    async def generate_report(
        self, drawings: list[SSQDrawing], period: int = 100
    ) -> AnalysisReport:
        """
        生成综合分析报告

        Args:
            drawings: 开奖数据列表
            period: 分析周期

        Returns:
            AnalysisReport: 综合分析报告
        """
        if not drawings:
            raise ValueError("开奖数据不能为空")

        self.logger.info(f"开始生成综合分析报告，分析周期：{period}期")

        # 执行所有分析
        frequency = await self.analyze_frequency(drawings, period)
        odd_even = await self.analyze_odd_even(drawings)
        sum_value = await self.analyze_sum_value(drawings)
        zone = await self.analyze_zone(drawings)
        missing = await self.analyze_missing(drawings)

        # 生成关键洞察
        key_insights = self._generate_insights(
            frequency, odd_even, sum_value, zone, missing
        )

        self.logger.info("综合分析报告生成完成")

        return AnalysisReport(
            analysis_period=period,
            total_drawings=len(drawings),
            frequency=frequency,
            odd_even=odd_even,
            sum_value=sum_value,
            zone=zone,
            missing=missing,
            key_insights=key_insights,
        )

    # ==================== 辅助方法 ====================

    def _generate_insights(
        self,
        frequency: FrequencyAnalysis,
        odd_even: OddEvenAnalysis,
        sum_value: SumValueAnalysis,
        zone: ZoneAnalysis,
        missing: MissingAnalysis,
    ) -> list[str]:
        """
        生成关键洞察（自动分析要点）

        Args:
            frequency: 频率分析结果
            odd_even: 奇偶比分析结果
            sum_value: 和值分析结果
            zone: 区间分析结果
            missing: 遗漏值分析结果

        Returns:
            list[str]: 关键洞察列表
        """
        insights = []

        # 热门号码洞察
        hot_red = ", ".join(map(str, frequency.hot_red_balls[:5]))
        insights.append(f"热门红球：{hot_red}（出现频率最高）")

        # 遗漏号码洞察
        high_missing = ", ".join(map(str, missing.high_missing_red[:3]))
        insights.append(f"高遗漏红球：{high_missing}（当前遗漏期数最长）")

        # 奇偶比洞察
        insights.append(f"最常见奇偶比：{odd_even.most_common_ratio}")

        # 和值洞察
        insights.append(
            f"和值推荐区间：{sum_value.recommended_range[0]}-{sum_value.recommended_range[1]}"
        )

        # 区间分布洞察
        insights.append(f"最常见区间分布：{zone.most_common_distribution}")

        return insights


__all__ = ["SSQAnalyzer"]
