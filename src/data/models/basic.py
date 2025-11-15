"""
基础数据模型

包含双色球的核心业务实体：
- SSQNumbers: 双色球号码组合
- SSQDrawing: 历史开奖记录
- DrawingStatistics: 开奖统计信息
"""

from datetime import date
from typing import Any

from pydantic import BaseModel, Field, field_validator


class SSQNumbers(BaseModel):
    """双色球号码组合（6红1蓝）"""

    red_balls: list[int] = Field(
        ...,
        description="红球号码列表，6个不重复的1-33之间的整数",
        min_length=6,
        max_length=6,
    )

    blue_ball: int = Field(
        ...,
        description="蓝球号码，1-16之间的整数",
        ge=1,
        le=16,
    )

    @field_validator("red_balls")
    @classmethod
    def validate_red_balls(cls, v: list[int]) -> list[int]:
        """验证红球合法性"""
        # 检查数量
        if len(v) != 6:
            raise ValueError("红球必须是6个号码")

        # 检查范围
        if any(ball < 1 or ball > 33 for ball in v):
            raise ValueError("红球号码必须在1-33之间")

        # 检查重复
        if len(set(v)) != 6:
            raise ValueError("红球号码不能重复")

        # 自动排序（保持一致性）
        return sorted(v)

    def to_display_string(self) -> str:
        """转换为展示字符串：01 07 15 23 28 33 + 08"""
        red_str = " ".join(f"{ball:02d}" for ball in self.red_balls)
        blue_str = f"{self.blue_ball:02d}"
        return f"{red_str} + {blue_str}"

    def calculate_sum(self) -> int:
        """计算红球和值"""
        return sum(self.red_balls)

    def get_odd_even_ratio(self) -> tuple[int, int]:
        """计算奇偶比（奇数个数, 偶数个数）"""
        odd_count = sum(1 for ball in self.red_balls if ball % 2 == 1)
        even_count = 6 - odd_count
        return (odd_count, even_count)

    def get_zone_distribution(self) -> tuple[int, int, int]:
        """计算区间分布（1-11区, 12-22区, 23-33区）"""
        zone1 = sum(1 for ball in self.red_balls if 1 <= ball <= 11)
        zone2 = sum(1 for ball in self.red_balls if 12 <= ball <= 22)
        zone3 = sum(1 for ball in self.red_balls if 23 <= ball <= 33)
        return (zone1, zone2, zone3)


class SSQDrawing(BaseModel):
    """双色球历史开奖记录"""

    period: str = Field(
        ...,
        description="期号，格式：2024001",
        pattern=r"^\d{7}$",
    )

    draw_date: date = Field(
        ...,
        description="开奖日期",
    )

    numbers: SSQNumbers = Field(
        ...,
        description="开奖号码",
    )

    sales_amount: int | None = Field(
        default=None,
        description="销售额（元），可选",
        ge=0,
    )

    prize_pool: int | None = Field(
        default=None,
        description="奖池金额（元），可选",
        ge=0,
    )

    data_source: str = Field(
        default="cwl",
        description="数据来源：cwl(官网) / 500cp(500彩票) / manual(手动录入)",
    )

    created_at: date = Field(
        default_factory=date.today,
        description="数据创建时间",
    )

    @field_validator("period")
    @classmethod
    def validate_period(cls, v: str) -> str:
        """验证期号格式：YYYYNNN（年份+期数）"""
        if len(v) != 7 or not v.isdigit():
            raise ValueError("期号格式错误，应为7位数字，如：2024001")

        year = int(v[:4])
        num = int(v[4:])

        if year < 2003 or year > 2100:  # 双色球2003年开始
            raise ValueError(f"年份 {year} 不合理")

        if num < 1 or num > 200:  # 每年最多约156期
            raise ValueError(f"期数 {num} 不合理")

        return v

    def get_year(self) -> int:
        """获取年份"""
        return int(self.period[:4])

    def get_period_number(self) -> int:
        """获取当年期数"""
        return int(self.period[4:])

    def to_dict_for_storage(self) -> dict[str, Any]:
        """转换为数据库存储格式"""
        return {
            "period": self.period,
            "draw_date": self.draw_date.isoformat(),
            "red_ball_1": self.numbers.red_balls[0],
            "red_ball_2": self.numbers.red_balls[1],
            "red_ball_3": self.numbers.red_balls[2],
            "red_ball_4": self.numbers.red_balls[3],
            "red_ball_5": self.numbers.red_balls[4],
            "red_ball_6": self.numbers.red_balls[5],
            "blue_ball": self.numbers.blue_ball,
            "sales_amount": self.sales_amount,
            "prize_pool": self.prize_pool,
            "data_source": self.data_source,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SSQDrawing":
        """从数据库格式构造对象"""
        return cls(
            period=data["period"],
            draw_date=date.fromisoformat(data["draw_date"]),
            numbers=SSQNumbers(
                red_balls=[
                    data["red_ball_1"],
                    data["red_ball_2"],
                    data["red_ball_3"],
                    data["red_ball_4"],
                    data["red_ball_5"],
                    data["red_ball_6"],
                ],
                blue_ball=data["blue_ball"],
            ),
            sales_amount=data.get("sales_amount"),
            prize_pool=data.get("prize_pool"),
            data_source=data.get("data_source", "cwl"),
            created_at=date.fromisoformat(data["created_at"]),
        )


class DrawingStatistics(BaseModel):
    """开奖数据集的统计信息"""

    total_count: int = Field(
        ...,
        description="总期数",
        ge=0,
    )

    date_range: tuple[date, date] = Field(
        ...,
        description="日期范围（最早日期, 最晚日期）",
    )

    period_range: tuple[str, str] = Field(
        ...,
        description="期号范围（最早期号, 最晚期号）",
    )

    years_covered: list[int] = Field(
        ...,
        description="涵盖的年份列表",
    )

    data_completeness: float = Field(
        ...,
        description="数据完整度（0-1），检测期号是否连续",
        ge=0.0,
        le=1.0,
    )

    missing_periods: list[str] = Field(
        default_factory=list,
        description="缺失的期号列表",
    )


__all__ = ["SSQNumbers", "SSQDrawing", "DrawingStatistics"]
