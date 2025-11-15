"""
遗漏值分析器

专门负责号码遗漏期数的计算和分析
"""

from collections import defaultdict
from typing import Any

from src.data.models.analysis import BallMissingInfo, MissingAnalysis
from src.data.models.basic import SSQDrawing
from src.utils.logger import get_logger

# 模块专用日志
logger = get_logger("missing_analyzer")


class MissingAnalyzer:
    """号码遗漏值分析器"""

    def __init__(self):
        """初始化遗漏分析器"""
        self.logger = logger

    async def analyze(self, drawings: list[SSQDrawing]) -> MissingAnalysis:
        """
        执行遗漏值分析

        Args:
            drawings: 开奖数据列表

        Returns:
            MissingAnalysis: 遗漏值分析结果
        """
        if not drawings:
            raise ValueError("开奖数据不能为空")

        # 当前期号（最新一期）
        current_period = drawings[0].period

        # 分析红球和蓝球
        red_missing_dict = self._analyze_red_balls(drawings)
        blue_missing_dict = self._analyze_blue_balls(drawings)

        # 构造遗漏信息对象
        red_missing_objs = [
            BallMissingInfo(
                ball=info["ball"],
                missing_count=info["missing_count"],
                max_missing=info["max_missing"],
                avg_missing=info["avg_missing"],
                last_appear_period=info["last_appear_period"],
            )
            for info in red_missing_dict.values()
        ]

        blue_missing_objs = [
            BallMissingInfo(
                ball=info["ball"],
                missing_count=info["missing_count"],
                max_missing=info["max_missing"],
                avg_missing=info["avg_missing"],
                last_appear_period=info["last_appear_period"],
            )
            for info in blue_missing_dict.values()
        ]

        # 按遗漏期数降序排序
        red_missing_objs.sort(key=lambda x: x.missing_count, reverse=True)
        blue_missing_objs.sort(key=lambda x: x.missing_count, reverse=True)

        return MissingAnalysis(
            analysis_period=len(drawings),
            current_period=current_period,
            red_ball_missing=red_missing_objs,
            blue_ball_missing=blue_missing_objs,
            high_missing_red=[m.ball for m in red_missing_objs[:10]],
            low_missing_red=[m.ball for m in red_missing_objs[-10:]],
        )

    def _analyze_red_balls(
        self, drawings: list[SSQDrawing]
    ) -> dict[int, dict[str, Any]]:
        """
        分析红球遗漏值

        Args:
            drawings: 开奖数据列表

        Returns:
            dict: 红球遗漏字典
        """
        # 初始化遗漏字典
        missing_dict: dict[int, dict[str, Any]] = {}
        for ball in range(1, 34):
            missing_dict[ball] = {
                "ball": ball,
                "missing_count": 0,
                "max_missing": 0,
                "appear_count": 0,
                "last_appear_period": None,
            }

        # 计算当前遗漏和出现次数
        for drawing in drawings:
            appeared_red = set(drawing.numbers.red_balls)
            for ball in range(1, 34):
                if ball in appeared_red:
                    if missing_dict[ball]["last_appear_period"] is None:
                        missing_dict[ball]["last_appear_period"] = drawing.period
                    missing_dict[ball]["appear_count"] += 1
                else:
                    if missing_dict[ball]["last_appear_period"] is None:
                        missing_dict[ball]["missing_count"] += 1

        # 计算历史最大遗漏
        temp_missing: dict[int, int] = defaultdict(int)
        for drawing in reversed(drawings):
            appeared_red = set(drawing.numbers.red_balls)
            for ball in range(1, 34):
                if ball not in appeared_red:
                    temp_missing[ball] += 1
                    if temp_missing[ball] > missing_dict[ball]["max_missing"]:
                        missing_dict[ball]["max_missing"] = temp_missing[ball]
                else:
                    temp_missing[ball] = 0

        # 当前遗漏也应计入最大遗漏
        for ball in range(1, 34):
            if missing_dict[ball]["missing_count"] > missing_dict[ball]["max_missing"]:
                missing_dict[ball]["max_missing"] = missing_dict[ball]["missing_count"]

        # 计算平均遗漏
        total_periods = len(drawings)
        for ball in range(1, 34):
            appear_count = missing_dict[ball]["appear_count"]
            if appear_count > 0:
                missing_dict[ball]["avg_missing"] = (
                    total_periods - appear_count
                ) / appear_count
            else:
                missing_dict[ball]["avg_missing"] = float(total_periods)

        return missing_dict

    def _analyze_blue_balls(
        self, drawings: list[SSQDrawing]
    ) -> dict[int, dict[str, Any]]:
        """
        分析蓝球遗漏值

        Args:
            drawings: 开奖数据列表

        Returns:
            dict: 蓝球遗漏字典
        """
        # 初始化遗漏字典
        missing_dict: dict[int, dict[str, Any]] = {}
        for ball in range(1, 17):
            missing_dict[ball] = {
                "ball": ball,
                "missing_count": 0,
                "max_missing": 0,
                "appear_count": 0,
                "last_appear_period": None,
            }

        # 计算当前遗漏和出现次数
        for drawing in drawings:
            appeared_blue = drawing.numbers.blue_ball
            for ball in range(1, 17):
                if ball == appeared_blue:
                    if missing_dict[ball]["last_appear_period"] is None:
                        missing_dict[ball]["last_appear_period"] = drawing.period
                    missing_dict[ball]["appear_count"] += 1
                else:
                    if missing_dict[ball]["last_appear_period"] is None:
                        missing_dict[ball]["missing_count"] += 1

        # 计算历史最大遗漏
        temp_missing: dict[int, int] = defaultdict(int)
        for drawing in reversed(drawings):
            appeared_blue = drawing.numbers.blue_ball
            for ball in range(1, 17):
                if ball != appeared_blue:
                    temp_missing[ball] += 1
                    if temp_missing[ball] > missing_dict[ball]["max_missing"]:
                        missing_dict[ball]["max_missing"] = temp_missing[ball]
                else:
                    temp_missing[ball] = 0

        # 当前遗漏也应计入最大遗漏
        for ball in range(1, 17):
            if missing_dict[ball]["missing_count"] > missing_dict[ball]["max_missing"]:
                missing_dict[ball]["max_missing"] = missing_dict[ball]["missing_count"]

        # 计算平均遗漏
        total_periods = len(drawings)
        for ball in range(1, 17):
            appear_count = missing_dict[ball]["appear_count"]
            if appear_count > 0:
                missing_dict[ball]["avg_missing"] = (
                    total_periods - appear_count
                ) / appear_count
            else:
                missing_dict[ball]["avg_missing"] = float(total_periods)

        return missing_dict


__all__ = ["MissingAnalyzer"]
