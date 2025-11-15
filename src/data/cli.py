"""
数据爬取命令行工具

提供数据爬取的 CLI 接口：
- 全量爬取
- 增量更新
- 限制数量爬取
"""

import asyncio
import sys
from datetime import datetime

from src.data.crawler import SSQCrawler
from src.data.database import init_database
from src.data.storage import SSQStorage
from src.utils.logger import get_logger

logger = get_logger("data-cli", "data-cli")


async def crawl_data(mode: str = "update", limit: int | None = None) -> None:
    """
    爬取双色球数据

    Args:
        mode: 爬取模式 - "full" (全量) / "update" (增量) / "latest" (最新N期)
        limit: 限制爬取数量（仅在 mode="latest" 时有效）
    """
    logger.info(f"开始爬取数据，模式: {mode}")
    start_time = datetime.now()

    # 初始化数据库
    try:
        init_database()
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        return

    # 创建存储实例
    storage = SSQStorage()

    # 创建爬虫实例
    async with SSQCrawler() as crawler:
        try:
            # 根据模式爬取数据
            if mode == "full":
                logger.info("执行全量爬取...")
                drawings = await crawler.fetch_all_drawings()

            elif mode == "update":
                logger.info("执行增量更新...")
                # 获取数据库中的最新期号
                latest_period = await storage.get_latest_period()

                if latest_period:
                    logger.info(f"数据库最新期号: {latest_period}")

                # 获取最新 200 期数据（确保覆盖增量部分）
                drawings = await crawler.fetch_latest_drawings(limit=200)

            elif mode == "latest":
                fetch_limit = limit or 100
                logger.info(f"获取最新 {fetch_limit} 期数据...")
                drawings = await crawler.fetch_latest_drawings(limit=fetch_limit)

            else:
                logger.error(f"未知的爬取模式: {mode}")
                return

            # 保存数据
            if drawings:
                logger.info(f"爬取到 {len(drawings)} 期数据")
                inserted = await storage.save_drawings(drawings)
                logger.info(f"成功保存 {inserted} 期新数据")

                # 统计信息
                total_count = await storage.count_drawings()
                logger.info(f"数据库总计: {total_count} 期")

            else:
                logger.warning("未爬取到任何数据")

        except Exception as e:
            logger.error(f"爬取失败: {e}", exc_info=True)
            return

    # 计算耗时
    elapsed = (datetime.now() - start_time).total_seconds()
    logger.info(f"爬取完成，耗时: {elapsed:.2f} 秒")


def main() -> None:
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="双色球数据爬取工具")

    parser.add_argument(
        "--mode",
        choices=["full", "update", "latest"],
        default="update",
        help="爬取模式：full=全量, update=增量更新, latest=最新N期",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="限制爬取数量（仅在 mode=latest 时有效）",
    )

    args = parser.parse_args()

    # 执行爬取
    try:
        asyncio.run(crawl_data(mode=args.mode, limit=args.limit))
    except KeyboardInterrupt:
        logger.warning("用户中断")
        sys.exit(1)
    except Exception as e:
        logger.error(f"执行失败: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
