"""
分析数据模型

包含各种数据分析结果：
- FrequencyAnalysis: 频率分析
- OddEvenAnalysis: 奇偶比分析
- SumValueAnalysis: 和值分析
- ZoneAnalysis: 区间分析
- MissingAnalysis: 遗漏值分析
- AnalysisReport: 综合分析报告
"""

from datetime import datetime

from pydantic import BaseModel, Field


# ==================== 频率分析 ====================


class BallFrequency(BaseModel):
    """单个号码的频率统计"""

    ball: int = Field(..., description="号码")
    count: int = Field(..., description="出现次数", ge=0)
    frequency: float = Field(..., description="出现频率（0-1）", ge=0.0, le=1.0)
    rank: int = Field(..., description="频率排名", ge=1)
    is_hot: bool = Field(..., description="是否为热号（前30%）")
    is_cold: bool = Field(..., description="是否为冷号（后30%）")


class FrequencyAnalysis(BaseModel):
    """号码频率分析结果"""

    analysis_period: int = Field(
        ...,
        description="分析周期（最近N期）",
        ge=1,
    )

    red_ball_frequency: list[BallFrequency] = Field(
        ...,
        description="红球频率统计（按频率降序）",
        min_length=33,
        max_length=33,
    )

    blue_ball_frequency: list[BallFrequency] = Field(
        ...,
        description="蓝球频率统计（按频率降序）",
        min_length=16,
        max_length=16,
    )

    hot_red_balls: list[int] = Field(
        ...,
        description="热门红球（频率前10）",
        max_length=10,
    )

    cold_red_balls: list[int] = Field(
        ...,
        description="冷门红球（频率后10）",
        max_length=10,
    )

    hot_blue_balls: list[int] = Field(
        ...,
        description="热门蓝球（频率前5）",
        max_length=5,
    )

    cold_blue_balls: list[int] = Field(
        ...,
        description="冷门蓝球（频率后5）",
        max_length=5,
    )

    def get_top_n_red(self, n: int = 10) -> list[int]:
        """获取出现频率前N的红球"""
        return [bf.ball for bf in self.red_ball_frequency[:n]]

    def get_bottom_n_red(self, n: int = 10) -> list[int]:
        """获取出现频率后N的红球"""
        return [bf.ball for bf in self.red_ball_frequency[-n:]]


# ==================== 奇偶比分析 ====================


class OddEvenRatioStat(BaseModel):
    """奇偶比统计"""

    ratio: str = Field(..., description="奇偶比，如：3:3、4:2")
    count: int = Field(..., description="出现次数", ge=0)
    frequency: float = Field(..., description="出现频率（0-1）", ge=0.0, le=1.0)
    percentage: float = Field(..., description="百分比（0-100）", ge=0.0, le=100.0)


class OddEvenAnalysis(BaseModel):
    """奇偶比分析结果"""

    analysis_period: int = Field(..., description="分析周期（最近N期）", ge=1)

    ratio_distribution: list[OddEvenRatioStat] = Field(
        ...,
        description="奇偶比分布统计（按频率降序）",
    )

    most_common_ratio: str = Field(
        ...,
        description="最常见的奇偶比",
    )

    avg_odd_count: float = Field(
        ...,
        description="平均奇数个数",
        ge=0.0,
        le=6.0,
    )

    avg_even_count: float = Field(
        ...,
        description="平均偶数个数",
        ge=0.0,
        le=6.0,
    )

    recommendation: str = Field(
        ...,
        description="推荐奇偶比",
    )


# ==================== 和值分析 ====================


class SumValueRange(BaseModel):
    """和值区间统计"""

    range_name: str = Field(..., description="区间名称，如：80-90")
    min_value: int = Field(..., description="最小值", ge=21)
    max_value: int = Field(..., description="最大值", le=183)
    count: int = Field(..., description="出现次数", ge=0)
    frequency: float = Field(..., description="出现频率（0-1）", ge=0.0, le=1.0)


class SumValueAnalysis(BaseModel):
    """和值分析结果"""

    analysis_period: int = Field(..., description="分析周期（最近N期）", ge=1)

    min_sum: int = Field(..., description="最小和值", ge=21, le=183)
    max_sum: int = Field(..., description="最大和值", ge=21, le=183)
    avg_sum: float = Field(..., description="平均和值", ge=21.0, le=183.0)
    median_sum: float = Field(..., description="中位数和值", ge=21.0, le=183.0)

    range_distribution: list[SumValueRange] = Field(
        ...,
        description="和值区间分布（按区间升序）",
    )

    most_common_range: str = Field(
        ...,
        description="最常见的和值区间",
    )

    recommended_range: tuple[int, int] = Field(
        ...,
        description="推荐和值范围（最小值, 最大值）",
    )


# ==================== 区间分析 ====================


class ZoneDistributionStat(BaseModel):
    """区间分布统计"""

    distribution: str = Field(..., description="区间分布，如：2:2:2、3:2:1")
    count: int = Field(..., description="出现次数", ge=0)
    frequency: float = Field(..., description="出现频率（0-1）", ge=0.0, le=1.0)


class ZoneAnalysis(BaseModel):
    """区间分析结果（红球分为1-11、12-22、23-33三区）"""

    analysis_period: int = Field(..., description="分析周期（最近N期）", ge=1)

    distribution_stats: list[ZoneDistributionStat] = Field(
        ...,
        description="区间分布统计（按频率降序）",
    )

    most_common_distribution: str = Field(
        ...,
        description="最常见的区间分布",
    )

    avg_zone1_count: float = Field(
        ...,
        description="1-11区平均个数",
        ge=0.0,
        le=6.0,
    )

    avg_zone2_count: float = Field(
        ...,
        description="12-22区平均个数",
        ge=0.0,
        le=6.0,
    )

    avg_zone3_count: float = Field(
        ...,
        description="23-33区平均个数",
        ge=0.0,
        le=6.0,
    )

    recommendation: str = Field(
        ...,
        description="推荐区间分布",
    )


# ==================== 遗漏值分析 ====================


class BallMissingInfo(BaseModel):
    """单个号码的遗漏信息"""

    ball: int = Field(..., description="号码")
    missing_count: int = Field(..., description="当前遗漏期数", ge=0)
    max_missing: int = Field(..., description="历史最大遗漏期数", ge=0)
    avg_missing: float = Field(..., description="平均遗漏期数", ge=0.0)
    last_appear_period: str | None = Field(
        default=None,
        description="最后出现期号",
    )


class MissingAnalysis(BaseModel):
    """遗漏值分析结果"""

    analysis_period: int = Field(..., description="分析周期（最近N期）", ge=1)
    current_period: str = Field(..., description="当前期号（参考期）")

    red_ball_missing: list[BallMissingInfo] = Field(
        ...,
        description="红球遗漏信息（按遗漏期数降序）",
        min_length=33,
        max_length=33,
    )

    blue_ball_missing: list[BallMissingInfo] = Field(
        ...,
        description="蓝球遗漏信息（按遗漏期数降序）",
        min_length=16,
        max_length=16,
    )

    high_missing_red: list[int] = Field(
        ...,
        description="高遗漏红球（遗漏期数前10）",
    )

    low_missing_red: list[int] = Field(
        ...,
        description="低遗漏红球（遗漏期数后10）",
    )

    def get_balls_missing_over(
        self, threshold: int, ball_type: str = "red"
    ) -> list[int]:
        """获取遗漏期数超过阈值的号码"""
        if ball_type == "red":
            return [
                info.ball
                for info in self.red_ball_missing
                if info.missing_count > threshold
            ]
        else:
            return [
                info.ball
                for info in self.blue_ball_missing
                if info.missing_count > threshold
            ]


# ==================== 综合分析报告 ====================


class AnalysisReport(BaseModel):
    """综合分析报告（整合所有分析结果）"""

    report_id: str = Field(
        default_factory=lambda: datetime.now().strftime("%Y%m%d%H%M%S"),
        description="报告ID（时间戳）",
    )

    generated_at: datetime = Field(
        default_factory=datetime.now,
        description="生成时间",
    )

    analysis_period: int = Field(
        ...,
        description="分析周期（最近N期）",
        ge=1,
    )

    total_drawings: int = Field(
        ...,
        description="分析的总期数",
        ge=1,
    )

    frequency: FrequencyAnalysis = Field(
        ...,
        description="频率分析",
    )

    odd_even: OddEvenAnalysis = Field(
        ...,
        description="奇偶比分析",
    )

    sum_value: SumValueAnalysis = Field(
        ...,
        description="和值分析",
    )

    zone: ZoneAnalysis = Field(
        ...,
        description="区间分析",
    )

    missing: MissingAnalysis = Field(
        ...,
        description="遗漏值分析",
    )

    key_insights: list[str] = Field(
        default_factory=list,
        description="关键洞察（自动生成的分析要点）",
    )

    def generate_summary_text(self) -> str:
        """生成文本摘要（用于 Prompt）"""
        return f"""
【综合分析报告】（最近 {self.analysis_period} 期）

一、频率分析
  热门红球：{", ".join(map(str, self.frequency.hot_red_balls))}
  冷门红球：{", ".join(map(str, self.frequency.cold_red_balls))}
  热门蓝球：{", ".join(map(str, self.frequency.hot_blue_balls))}

二、奇偶比分析
  最常见奇偶比：{self.odd_even.most_common_ratio}
  推荐奇偶比：{self.odd_even.recommendation}

三、和值分析
  平均和值：{self.sum_value.avg_sum:.1f}
  推荐和值范围：{self.sum_value.recommended_range[0]}-{self.sum_value.recommended_range[1]}

四、区间分析
  最常见区间分布：{self.zone.most_common_distribution}
  推荐区间分布：{self.zone.recommendation}

五、遗漏值分析
  高遗漏红球：{", ".join(map(str, self.missing.high_missing_red[:5]))}
  低遗漏红球：{", ".join(map(str, self.missing.low_missing_red[:5]))}
        """.strip()


__all__ = [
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
]
