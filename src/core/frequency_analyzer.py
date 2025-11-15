"""
频率分析器

专门负责红球和蓝球出现频率的统计分析
"""

import pandas as pd

from src.data.models.analysis import BallFrequency, FrequencyAnalysis
from src.data.models.basic import SSQDrawing
from src.utils.logger import get_logger

# 模块专用日志
logger = get_logger("frequency_analyzer")


class FrequencyAnalyzer:
    """号码频率分析器"""

    def __init__(self):
        """初始化频率分析器"""
        self.logger = logger

    async def analyze(
        self, drawings: list[SSQDrawing], period: int = 100
    ) -> FrequencyAnalysis:
        """
        执行频率分析

        Args:
            drawings: 开奖数据列表
            period: 分析周期

        Returns:
            FrequencyAnalysis: 频率分析结果
        """
        if not drawings:
            raise ValueError("开奖数据不能为空")

        total_periods = len(drawings)

        # 分析红球和蓝球频率
        red_ball_frequencies = self._analyze_red_balls(drawings, total_periods)
        blue_ball_frequencies = self._analyze_blue_balls(drawings, total_periods)

        # 构造结果对象
        red_freq_objs = [BallFrequency(**item) for item in red_ball_frequencies]
        blue_freq_objs = [BallFrequency(**item) for item in blue_ball_frequencies]

        return FrequencyAnalysis(
            analysis_period=period,
            red_ball_frequency=red_freq_objs,
            blue_ball_frequency=blue_freq_objs,
            hot_red_balls=[bf.ball for bf in red_freq_objs[:10]],
            cold_red_balls=[bf.ball for bf in red_freq_objs[-10:]],
            hot_blue_balls=[bf.ball for bf in blue_freq_objs[:5]],
            cold_blue_balls=[bf.ball for bf in blue_freq_objs[-5:]],
        )

    def _analyze_red_balls(
        self, drawings: list[SSQDrawing], total_periods: int
    ) -> list[dict]:
        """
        分析红球频率

        Args:
            drawings: 开奖数据列表
            total_periods: 总期数

        Returns:
            list[dict]: 红球频率列表
        """
        # 使用 pandas 进行向量化统计
        red_df = self._get_red_balls_df(drawings)
        red_counts = red_df.stack().value_counts().to_dict()

        # 补全所有红球（1-33）
        red_ball_frequencies = []
        for ball in range(1, 34):
            count = red_counts.get(ball, 0)
            freq = count / total_periods if total_periods > 0 else 0.0
            red_ball_frequencies.append({"ball": ball, "count": count, "frequency": freq})

        # 按频率降序排序
        red_ball_frequencies.sort(key=lambda x: x["count"], reverse=True)

        # 添加排名和热冷标记
        for rank, item in enumerate(red_ball_frequencies, start=1):
            item["rank"] = rank
            item["is_hot"] = rank <= 10
            item["is_cold"] = rank > 23

        return red_ball_frequencies

    def _analyze_blue_balls(
        self, drawings: list[SSQDrawing], total_periods: int
    ) -> list[dict]:
        """
        分析蓝球频率

        Args:
            drawings: 开奖数据列表
            total_periods: 总期数

        Returns:
            list[dict]: 蓝球频率列表
        """
        # 使用 pandas 进行向量化统计
        blue_df = self._get_blue_balls_df(drawings)
        blue_counts = blue_df.value_counts().to_dict()

        # 补全所有蓝球（1-16）
        blue_ball_frequencies = []
        for ball in range(1, 17):
            count = blue_counts.get(ball, 0)
            freq = count / total_periods if total_periods > 0 else 0.0
            blue_ball_frequencies.append({"ball": ball, "count": count, "frequency": freq})

        # 按频率降序排序
        blue_ball_frequencies.sort(key=lambda x: x["count"], reverse=True)

        # 添加排名和热冷标记
        for rank, item in enumerate(blue_ball_frequencies, start=1):
            item["rank"] = rank
            item["is_hot"] = rank <= 5
            item["is_cold"] = rank > 11

        return blue_ball_frequencies

    def _get_red_balls_df(self, drawings: list[SSQDrawing]) -> pd.DataFrame:
        """
        将红球数据转为 pandas DataFrame

        Args:
            drawings: 开奖数据列表

        Returns:
            pd.DataFrame: 红球数据框（每行6个红球）
        """
        red_balls_list = [d.numbers.red_balls for d in drawings]
        return pd.DataFrame(red_balls_list, columns=list(range(6)))

    def _get_blue_balls_df(self, drawings: list[SSQDrawing]) -> pd.Series:
        """
        将蓝球数据转为 pandas Series

        Args:
            drawings: 开奖数据列表

        Returns:
            pd.Series: 蓝球数据
        """
        blue_balls_list = [d.numbers.blue_ball for d in drawings]
        return pd.Series(blue_balls_list)


__all__ = ["FrequencyAnalyzer"]
