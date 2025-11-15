"""
预测引擎命令行工具

用于测试和演示预测功能。

用法:
    python -m src.core.cli_predictor --strategy balanced --count 3
    python -m src.core.cli_predictor --strategy conservative --periods 50
    python -m src.core.cli_predictor --strategy aggressive --count 1
"""

import argparse
import asyncio

from src.core.predictor import SSQPredictor
from src.data.models.prediction import PredictionStrategy


async def main() -> None:
    """主函数"""
    parser = argparse.ArgumentParser(
        description="双色球预测工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python -m src.core.cli_predictor --strategy balanced --count 3
  python -m src.core.cli_predictor --strategy conservative --periods 50
  python -m src.core.cli_predictor --strategy aggressive --count 1
        """,
    )

    parser.add_argument(
        "--strategy",
        choices=["conservative", "aggressive", "balanced"],
        default="balanced",
        help="预测策略（保守型/激进型/均衡型）",
    )

    parser.add_argument(
        "--count",
        type=int,
        default=3,
        help="预测组数（默认 3 组）",
    )

    parser.add_argument(
        "--periods",
        type=int,
        default=100,
        help="参考期数（默认 100 期）",
    )

    args = parser.parse_args()

    # 转换策略
    strategy_map = {
        "conservative": PredictionStrategy.CONSERVATIVE,
        "aggressive": PredictionStrategy.AGGRESSIVE,
        "balanced": PredictionStrategy.BALANCED,
    }
    strategy = strategy_map[args.strategy]

    # 创建预测器
    predictor = SSQPredictor()

    # 显示预测信息
    print("\n" + "=" * 60)
    print("双色球预测系统")
    print("=" * 60)
    print(f"策略: {args.strategy} ({strategy.display_name})")
    print(f"参考期数: {args.periods}")
    print(f"预测组数: {args.count}")
    print("=" * 60)
    print("\n正在生成预测...\n")

    try:
        # 执行预测
        results = await predictor.predict_batch(
            count=args.count,
            strategy=strategy,
            reference_periods=args.periods,
        )

        # 展示结果
        print("预测结果:")
        print("-" * 60)

        for i, result in enumerate(results, 1):
            red_balls_str = " ".join([f"{b:02d}" for b in result["red_balls"]])
            blue_ball_str = f"{result['blue_ball']:02d}"

            print(f"\n【预测 {i}】")
            print(f"  红球: {red_balls_str}")
            print(f"  蓝球: {blue_ball_str}")
            print(f"  置信度: {result['confidence']:.0%}")
            print(f"  理由: {result['reasoning']}")

        print("\n" + "-" * 60)
        print(f"模型: {results[0]['model_used']}")
        print(
            f"Token 使用: {results[0]['token_usage']['total_tokens']} "
            f"(输入: {results[0]['token_usage']['prompt_tokens']}, "
            f"输出: {results[0]['token_usage']['completion_tokens']})"
        )
        print("=" * 60 + "\n")

    except Exception as e:
        print(f"\n预测失败: {e}\n")
        import traceback

        traceback.print_exc()
        exit(1)


if __name__ == "__main__":
    asyncio.run(main())
