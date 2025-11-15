"""
双色球预测系统 - 主入口

仅用于命令行测试和系统验证
API 服务使用 scripts/start-api.sh 启动
"""

import sys
from pathlib import Path

# 将项目根目录添加到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.data.database import get_drawings_count, init_database
from src.data.models import SSQDrawing, SSQNumbers
from src.utils.config import settings
from src.utils.logger import logger, setup_logger


def test_system() -> None:
    """测试系统各模块是否正常工作"""

    logger.info("=" * 50)
    logger.info("双色球预测系统 - 系统测试")
    logger.info("=" * 50)

    # 1. 测试配置加载
    logger.info("\n【1. 配置测试】")
    logger.info(f"应用名称: {settings.app.app_name}")
    logger.info(f"应用版本: {settings.app.app_version}")
    logger.info(f"调试模式: {settings.app.debug}")
    logger.info(f"数据库路径: {settings.database.database_path}")
    logger.info(f"LLM 供应商: {settings.llm.llm_provider}")
    logger.info(f"LLM 模型: {settings.llm.llm_model}")

    # 2. 测试数据模型
    logger.info("\n【2. 数据模型测试】")
    try:
        # 创建测试号码
        test_numbers = SSQNumbers(red_balls=[1, 7, 15, 23, 28, 33], blue_ball=8)
        logger.info(f"测试号码: {test_numbers.to_display_string()}")
        logger.info(f"红球和值: {test_numbers.calculate_sum()}")
        logger.info(f"奇偶比: {test_numbers.get_odd_even_ratio()}")
        logger.info(f"区间分布: {test_numbers.get_zone_distribution()}")

        # 创建测试开奖记录
        test_drawing = SSQDrawing(
            period="2024001",
            draw_date="2024-01-02",
            numbers=test_numbers,
            data_source="test",
        )
        logger.info(f"测试期号: {test_drawing.period}")
        logger.info(f"开奖日期: {test_drawing.draw_date}")

        logger.info("✓ 数据模型测试通过")
    except Exception as e:
        logger.error(f"✗ 数据模型测试失败: {e}")

    # 3. 测试数据库
    logger.info("\n【3. 数据库测试】")
    try:
        # 初始化数据库
        init_database()

        # 查询记录数
        from src.data.database import db_session

        with db_session() as conn:
            count = get_drawings_count(conn)
            logger.info(f"数据库记录数: {count}")

        logger.info("✓ 数据库测试通过")
    except Exception as e:
        logger.error(f"✗ 数据库测试失败: {e}")

    # 测试完成
    logger.info("\n" + "=" * 50)
    logger.info("系统测试完成")
    logger.info("=" * 50)


def main() -> None:
    """主函数"""

    # 初始化日志系统
    setup_logger(
        level=settings.app.log_level,
        console_output=True,
    )

    # 运行系统测试
    test_system()


if __name__ == "__main__":
    main()
