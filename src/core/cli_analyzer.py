"""
数据分析命令行工具

用于测试和使用数据分析功能

用法:
    python -m src.core.cli_analyzer --period 100
    python -m src.core.cli_analyzer --type frequency --period 50
    python -m src.core.cli_analyzer --type all
"""

import argparse
import asyncio
import json
import time
from pathlib import Path

from src.core.analyzer import SSQAnalyzer
from src.data.storage import SSQStorage
from src.utils.logger import get_logger, setup_logger

# 初始化日志
setup_logger(level="INFO")
logger = get_logger("cli_analyzer")


async def run_frequency_analysis(
    analyzer: SSQAnalyzer, drawings: list, period: int
) -> None:
    """
    执行频率分析

    Args:
        analyzer: 分析器实例
        drawings: 开奖数据
        period: 分析周期
    """
    logger.info(f"执行频率分析（最近{period}期）...")

    start_time = time.time()
    result = await analyzer.analyze_frequency(drawings, period)
    elapsed = (time.time() - start_time) * 1000

    print("\n" + "=" * 80)
    print(f"【频率分析】（分析周期：{result.analysis_period}期，耗时：{elapsed:.2f}ms）")
    print("=" * 80)

    print("\n▶ 热门红球（前10）：")
    for bf in result.red_ball_frequency[:10]:
        print(f"  {bf.ball:2d}号 - 出现{bf.count:3d}次 | 频率：{bf.frequency:.2%}")

    print("\n▶ 冷门红球（后10）：")
    for bf in result.red_ball_frequency[-10:]:
        print(f"  {bf.ball:2d}号 - 出现{bf.count:3d}次 | 频率：{bf.frequency:.2%}")

    print("\n▶ 热门蓝球（前5）：")
    for bf in result.blue_ball_frequency[:5]:
        print(f"  {bf.ball:2d}号 - 出现{bf.count:3d}次 | 频率：{bf.frequency:.2%}")

    print("\n" + "=" * 80 + "\n")


async def run_odd_even_analysis(
    analyzer: SSQAnalyzer, drawings: list
) -> None:
    """
    执行奇偶比分析

    Args:
        analyzer: 分析器实例
        drawings: 开奖数据
    """
    logger.info("执行奇偶比分析...")

    start_time = time.time()
    result = await analyzer.analyze_odd_even(drawings)
    elapsed = (time.time() - start_time) * 1000

    print("\n" + "=" * 80)
    print(f"【奇偶比分析】（分析周期：{result.analysis_period}期，耗时：{elapsed:.2f}ms）")
    print("=" * 80)

    print(f"\n▶ 平均奇数：{result.avg_odd_count:.2f}个")
    print(f"▶ 平均偶数：{result.avg_even_count:.2f}个")
    print(f"▶ 最常见奇偶比：{result.most_common_ratio}")
    print(f"▶ 推荐奇偶比：{result.recommendation}")

    print("\n▶ 奇偶比分布（前10）：")
    for stat in result.ratio_distribution[:10]:
        print(f"  {stat.ratio:5s} - 出现{stat.count:3d}次 | 占比：{stat.percentage:.2f}%")

    print("\n" + "=" * 80 + "\n")


async def run_sum_value_analysis(
    analyzer: SSQAnalyzer, drawings: list
) -> None:
    """
    执行和值分析

    Args:
        analyzer: 分析器实例
        drawings: 开奖数据
    """
    logger.info("执行和值分析...")

    start_time = time.time()
    result = await analyzer.analyze_sum_value(drawings)
    elapsed = (time.time() - start_time) * 1000

    print("\n" + "=" * 80)
    print(f"【和值分析】（分析周期：{result.analysis_period}期，耗时：{elapsed:.2f}ms）")
    print("=" * 80)

    print(f"\n▶ 最小和值：{result.min_sum}")
    print(f"▶ 最大和值：{result.max_sum}")
    print(f"▶ 平均和值：{result.avg_sum:.2f}")
    print(f"▶ 中位数和值：{result.median_sum:.2f}")
    print(f"▶ 最常见区间：{result.most_common_range}")
    print(f"▶ 推荐范围：{result.recommended_range[0]} - {result.recommended_range[1]}")

    print("\n▶ 和值区间分布：")
    for stat in result.range_distribution:
        bar = "█" * int(stat.frequency * 50)
        print(f"  {stat.range_name:12s} - {stat.count:3d}次 | {bar}")

    print("\n" + "=" * 80 + "\n")


async def run_zone_analysis(
    analyzer: SSQAnalyzer, drawings: list
) -> None:
    """
    执行区间分析

    Args:
        analyzer: 分析器实例
        drawings: 开奖数据
    """
    logger.info("执行区间分析...")

    start_time = time.time()
    result = await analyzer.analyze_zone(drawings)
    elapsed = (time.time() - start_time) * 1000

    print("\n" + "=" * 80)
    print(f"【区间分析】（分析周期：{result.analysis_period}期，耗时：{elapsed:.2f}ms）")
    print("=" * 80)

    print(f"\n▶ 第一区（1-11）平均个数：{result.avg_zone1_count:.2f}个")
    print(f"▶ 第二区（12-22）平均个数：{result.avg_zone2_count:.2f}个")
    print(f"▶ 第三区（23-33）平均个数：{result.avg_zone3_count:.2f}个")
    print(f"▶ 最常见区间分布：{result.most_common_distribution}")
    print(f"▶ 推荐区间分布：{result.recommendation}")

    print("\n▶ 区间分布统计（前10）：")
    for stat in result.distribution_stats[:10]:
        bar = "█" * int(stat.frequency * 50)
        print(f"  {stat.distribution:7s} - {stat.count:3d}次 | {bar}")

    print("\n" + "=" * 80 + "\n")


async def run_missing_analysis(
    analyzer: SSQAnalyzer, drawings: list
) -> None:
    """
    执行遗漏值分析

    Args:
        analyzer: 分析器实例
        drawings: 开奖数据
    """
    logger.info("执行遗漏值分析...")

    start_time = time.time()
    result = await analyzer.analyze_missing(drawings)
    elapsed = (time.time() - start_time) * 1000

    print("\n" + "=" * 80)
    print(f"【遗漏值分析】（当前期号：{result.current_period}，耗时：{elapsed:.2f}ms）")
    print("=" * 80)

    print("\n▶ 高遗漏红球（前10）：")
    for info in result.red_ball_missing[:10]:
        print(
            f"  {info.ball:2d}号 - 当前遗漏{info.missing_count:2d}期 | "
            f"最大遗漏{info.max_missing:2d}期 | 平均遗漏{info.avg_missing:.2f}期"
        )

    print("\n▶ 低遗漏红球（后10）：")
    for info in result.red_ball_missing[-10:]:
        print(
            f"  {info.ball:2d}号 - 当前遗漏{info.missing_count:2d}期 | "
            f"最后出现：{info.last_appear_period or '未出现'}"
        )

    print("\n▶ 蓝球遗漏情况（前5）：")
    for info in result.blue_ball_missing[:5]:
        print(
            f"  {info.ball:2d}号 - 当前遗漏{info.missing_count:2d}期 | "
            f"最大遗漏{info.max_missing:2d}期 | 平均遗漏{info.avg_missing:.2f}期"
        )

    print("\n" + "=" * 80 + "\n")


async def run_comprehensive_analysis(
    analyzer: SSQAnalyzer, drawings: list, period: int
) -> None:
    """
    执行综合分析

    Args:
        analyzer: 分析器实例
        drawings: 开奖数据
        period: 分析周期
    """
    logger.info(f"执行综合分析（最近{period}期）...")

    start_time = time.time()
    report = await analyzer.generate_report(drawings, period)
    elapsed = (time.time() - start_time) * 1000

    print("\n" + "=" * 80)
    print(f"【综合分析报告】（总计{report.total_drawings}期，耗时：{elapsed:.2f}ms）")
    print("=" * 80)

    print(f"\n报告ID: {report.report_id}")
    print(f"生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}")

    print("\n▶ 关键洞察：")
    for idx, insight in enumerate(report.key_insights, start=1):
        print(f"  {idx}. {insight}")

    print("\n" + "=" * 80)
    print("📊 详细分析结果")
    print("=" * 80)

    # 频率分析摘要
    print("\n【1. 频率分析】")
    hot_red = ", ".join(map(str, report.frequency.hot_red_balls[:5]))
    cold_red = ", ".join(map(str, report.frequency.cold_red_balls[:5]))
    print(f"  热门红球（前5）：{hot_red}")
    print(f"  冷门红球（后5）：{cold_red}")

    # 奇偶比分析摘要
    print("\n【2. 奇偶比分析】")
    print(f"  最常见奇偶比：{report.odd_even.most_common_ratio}")
    print(f"  推荐奇偶比：{report.odd_even.recommendation}")

    # 和值分析摘要
    print("\n【3. 和值分析】")
    print(f"  平均和值：{report.sum_value.avg_sum:.2f}")
    print(
        f"  推荐范围：{report.sum_value.recommended_range[0]} - "
        f"{report.sum_value.recommended_range[1]}"
    )

    # 区间分析摘要
    print("\n【4. 区间分析】")
    print(f"  最常见区间分布：{report.zone.most_common_distribution}")
    print(f"  推荐区间分布：{report.zone.recommendation}")

    # 遗漏值分析摘要
    print("\n【5. 遗漏值分析】")
    high_missing = ", ".join(map(str, report.missing.high_missing_red[:5]))
    low_missing = ", ".join(map(str, report.missing.low_missing_red[:5]))
    print(f"  高遗漏红球（前5）：{high_missing}")
    print(f"  低遗漏红球（后5）：{low_missing}")

    print("\n" + "=" * 80 + "\n")

    # 可选：保存报告到文件
    save_report_to_file(report)


def save_report_to_file(report) -> None:
    """
    保存报告到 JSON 文件

    Args:
        report: 分析报告
    """
    output_dir = Path("data/analysis_reports")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"report_{report.report_id}.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(report.model_dump(), f, ensure_ascii=False, indent=2, default=str)

    logger.info(f"报告已保存至: {output_file}")
    print(f"💾 报告已保存至: {output_file}")


async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="双色球数据分析命令行工具")
    parser.add_argument(
        "--period",
        type=int,
        default=100,
        help="分析周期（期数），默认100期",
    )
    parser.add_argument(
        "--type",
        choices=["frequency", "odd_even", "sum", "zone", "missing", "all"],
        default="all",
        help="分析类型，默认all（全部分析）",
    )
    args = parser.parse_args()

    logger.info("=" * 80)
    logger.info("双色球数据分析工具启动")
    logger.info("=" * 80)

    # 加载数据
    logger.info(f"从数据库加载最近{args.period}期数据...")
    storage = SSQStorage()
    drawings = await storage.get_latest_drawings(limit=args.period)

    if not drawings:
        logger.error("数据库中没有数据，请先执行数据爬取任务")
        return

    logger.info(f"成功加载 {len(drawings)} 期数据")

    # 创建分析器
    analyzer = SSQAnalyzer()

    # 根据类型执行分析
    if args.type == "all":
        await run_comprehensive_analysis(analyzer, drawings, args.period)
    elif args.type == "frequency":
        await run_frequency_analysis(analyzer, drawings, args.period)
    elif args.type == "odd_even":
        await run_odd_even_analysis(analyzer, drawings)
    elif args.type == "sum":
        await run_sum_value_analysis(analyzer, drawings)
    elif args.type == "zone":
        await run_zone_analysis(analyzer, drawings)
    elif args.type == "missing":
        await run_missing_analysis(analyzer, drawings)

    logger.info("分析完成！")


if __name__ == "__main__":
    asyncio.run(main())
