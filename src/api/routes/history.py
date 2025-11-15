"""
历史数据接口路由

提供历史开奖数据相关的 API 接口:
- GET /history/latest - 获取最新开奖数据
- GET /history/list - 获取历史开奖列表(分页)
- GET /history/{period} - 获取指定期号数据
- POST /history/update - 手动触发数据更新(调用爬虫)
"""

import asyncio
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies import get_ssq_storage
from src.data.crawler import SSQCrawler
from src.data.storage import SSQStorage
from src.utils.logger import get_logger

# 创建路由
router = APIRouter(prefix="/history", tags=["历史数据"])

# 模块日志
logger = get_logger("api.routes.history", "api")


@router.get("/latest")
async def get_latest(
    limit: int = Query(default=1, ge=1, le=100),
    storage: SSQStorage = Depends(get_ssq_storage),
):
    """
    获取最新开奖数据

    Args:
        limit: 返回期数 (1-100)
        storage: 存储实例（依赖注入）

    Returns:
        dict: 最新开奖数据
    """
    try:
        logger.info(f"收到获取最新开奖数据请求: limit={limit}")

        drawings = await storage.get_latest_drawings(limit=limit)

        if not drawings:
            return {
                "success": True,
                "data": {"drawings": [], "total_count": 0},
                "message": "暂无数据",
                "timestamp": datetime.now().isoformat(),
            }

        # 转换为字典格式
        drawings_data = []
        for drawing in drawings:
            drawings_data.append(
                {
                    "period": drawing.period,
                    "draw_date": drawing.draw_date.isoformat(),
                    "red_balls": drawing.numbers.red_balls,
                    "blue_ball": drawing.numbers.blue_ball,
                    "sales_amount": drawing.sales_amount,
                    "prize_pool": drawing.prize_pool,
                    "data_source": drawing.data_source,
                    "created_at": drawing.created_at.isoformat(),
                }
            )

        return {
            "success": True,
            "data": {"drawings": drawings_data, "total_count": len(drawings_data)},
            "message": "获取成功",
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        logger.error(f"获取最新开奖数据失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "获取数据失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.get("/list")
async def get_list(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    year: int | None = Query(default=None, ge=2003, le=2100),
    start_date: str | None = None,
    end_date: str | None = None,
    sort: str = Query(default="desc", pattern="^(asc|desc)$"),
    storage: SSQStorage = Depends(get_ssq_storage),
):
    """
    分页获取历史开奖列表

    Args:
        page: 页码（从1开始）
        page_size: 每页数量 (1-100)
        year: 筛选年份（可选）
        start_date: 开始日期（YYYY-MM-DD，可选）
        end_date: 结束日期（YYYY-MM-DD，可选）
        sort: 排序方式 (asc/desc)
        storage: 存储实例（依赖注入）

    Returns:
        dict: 分页的历史开奖数据
    """
    try:
        logger.info(
            f"收到获取历史开奖列表请求: page={page}, page_size={page_size}, "
            f"year={year}, start_date={start_date}, end_date={end_date}, sort={sort}"
        )

        # 如果指定了日期范围，使用日期查询
        if start_date and end_date:
            start = date.fromisoformat(start_date)
            end = date.fromisoformat(end_date)
            all_drawings = await storage.get_drawings_by_date_range(start, end)
        elif year:
            # 如果指定了年份，查询该年的数据
            start = date(year, 1, 1)
            end = date(year, 12, 31)
            all_drawings = await storage.get_drawings_by_date_range(start, end)
        else:
            # 否则获取所有数据（这里限制为最近1000期以提高性能）
            all_drawings = await storage.get_latest_drawings(limit=1000)

        # 排序
        if sort == "asc":
            all_drawings.sort(key=lambda x: x.period)
        else:
            all_drawings.sort(key=lambda x: x.period, reverse=True)

        # 分页
        total_items = len(all_drawings)
        total_pages = (total_items + page_size - 1) // page_size
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_drawings = all_drawings[start_idx:end_idx]

        # 转换为字典格式
        drawings_data = []
        for drawing in page_drawings:
            drawings_data.append(
                {
                    "period": drawing.period,
                    "draw_date": drawing.draw_date.isoformat(),
                    "red_balls": drawing.numbers.red_balls,
                    "blue_ball": drawing.numbers.blue_ball,
                }
            )

        return {
            "success": True,
            "data": {
                "items": drawings_data,
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total_items": total_items,
                    "total_pages": total_pages,
                    "has_next": page < total_pages,
                    "has_prev": page > 1,
                },
            },
            "message": "获取成功",
            "timestamp": datetime.now().isoformat(),
        }

    except ValueError as e:
        logger.error(f"参数错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error_code": "INVALID_PARAMETER",
                "error_message": str(e),
                "timestamp": datetime.now().isoformat(),
            },
        )
    except Exception as e:
        logger.error(f"获取历史开奖列表失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "获取数据失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.get("/{period}")
async def get_by_period(
    period: str,
    storage: SSQStorage = Depends(get_ssq_storage),
):
    """
    获取指定期号的开奖数据

    Args:
        period: 期号（7位数字）
        storage: 存储实例（依赖注入）

    Returns:
        dict: 指定期号的开奖数据
    """
    try:
        logger.info(f"收到获取指定期号数据请求: period={period}")

        # 验证期号格式
        if not period.isdigit() or len(period) != 7:
            raise ValueError("期号格式错误，应为7位数字")

        drawing = await storage.get_drawing_by_period(period)

        if not drawing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error_code": "DRAWING_NOT_FOUND",
                    "error_message": f"期号 {period} 不存在",
                    "timestamp": datetime.now().isoformat(),
                },
            )

        return {
            "success": True,
            "data": {
                "period": drawing.period,
                "draw_date": drawing.draw_date.isoformat(),
                "red_balls": drawing.numbers.red_balls,
                "blue_ball": drawing.numbers.blue_ball,
                "sales_amount": drawing.sales_amount,
                "prize_pool": drawing.prize_pool,
                "data_source": drawing.data_source,
                "created_at": drawing.created_at.isoformat(),
            },
            "message": "获取成功",
            "timestamp": datetime.now().isoformat(),
        }

    except ValueError as e:
        logger.error(f"参数错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error_code": "INVALID_PERIOD",
                "error_message": str(e),
                "timestamp": datetime.now().isoformat(),
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取指定期号数据失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "获取数据失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.post("/update")
async def update_data(
    mode: str = Query(default="incremental", pattern="^(incremental|full)$"),
    force: bool = False,
    storage: SSQStorage = Depends(get_ssq_storage),
):
    """
    手动触发数据更新（调用爬虫）

    Args:
        mode: 更新模式 (incremental增量/full全量)
        force: 是否强制更新（忽略缓存）
        storage: 存储实例（依赖注入）

    Returns:
        dict: 更新结果
    """
    try:
        logger.info(f"收到数据更新请求: mode={mode}, force={force}")

        start_time = datetime.now()

        # 创建爬虫实例并初始化 HTTP 客户端
        crawler = SSQCrawler()

        # 使用异步上下文管理器确保资源正确释放
        async with crawler:
            # 执行爬取
            if mode == "full":
                # 全量爬取
                logger.info("执行全量爬取...")
                drawings = await crawler.fetch_all_drawings()
            else:
                # 增量爬取
                logger.info("执行增量爬取...")
                latest_period = await storage.get_latest_period()
                logger.info(f"数据库最新期号: {latest_period}")
                drawings = await crawler.fetch_latest_drawings(limit=50)

            # 保存到数据库
            logger.info(f"爬取完成，共获取 {len(drawings)} 条数据，开始保存...")
            new_count = await storage.save_drawings(drawings)
            total_count = await storage.count_drawings()
            latest_period = await storage.get_latest_period()

        duration = (datetime.now() - start_time).total_seconds()

        return {
            "success": True,
            "data": {
                "new_count": new_count,
                "updated_count": 0,
                "total_count": total_count,
                "latest_period": latest_period,
                "duration": duration,
            },
            "message": "数据更新成功",
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        logger.error(f"数据更新失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "success": False,
                "error_code": "CRAWLER_ERROR",
                "error_message": "爬虫执行失败",
                "detail": {"reason": str(e)},
                "timestamp": datetime.now().isoformat(),
            },
        )


__all__ = ["router"]
