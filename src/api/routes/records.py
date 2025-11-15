"""
记录管理接口路由

提供预测记录管理相关的 API 接口:
- GET /records/predictions - 获取预测记录(分页)
- GET /records/predictions/{id} - 获取预测详情
- DELETE /records/predictions/{id} - 删除预测记录
- GET /records/stats - 获取预测统计
- GET /records/dashboard-stats - 获取仪表盘统计数据
"""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.api.dependencies import get_prediction_storage, get_ssq_storage
from src.data.storage import PredictionStorage, SSQStorage
from src.utils.logger import get_logger

# 创建路由
router = APIRouter(prefix="/records", tags=["记录管理"])

# 模块日志
logger = get_logger("api.routes.records", "api")


@router.get("/predictions")
async def get_predictions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
    strategy: str | None = None,
    storage: PredictionStorage = Depends(get_prediction_storage),
):
    """
    获取预测记录列表（分页）

    Args:
        page: 页码（从1开始）
        page_size: 每页数量 (1-50)
        strategy: 筛选策略（可选）
        storage: 预测记录存储实例（依赖注入）

    Returns:
        dict: 分页的预测记录
    """
    try:
        logger.info(
            f"收到获取预测记录请求: page={page}, "
            f"page_size={page_size}, strategy={strategy}"
        )

        # 加载所有记录
        all_records = storage.load_records(limit=None)

        # 筛选策略
        if strategy:
            all_records = [r for r in all_records if r.strategy == strategy]

        # 分页
        total_items = len(all_records)
        total_pages = (total_items + page_size - 1) // page_size
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_records = all_records[start_idx:end_idx]

        # 转换为字典格式
        records_data = []
        for record in page_records:
            record_dict = record.model_dump()
            # 转换日期时间为ISO格式字符串
            record_dict["created_at"] = record.created_at.isoformat()
            record_dict["updated_at"] = record.updated_at.isoformat()
            if record.generated_at:
                record_dict["generated_at"] = record.generated_at.isoformat()
            records_data.append(record_dict)

        return {
            "success": True,
            "data": {
                "items": records_data,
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

    except Exception as e:
        logger.error(f"获取预测记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "获取记录失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.get("/predictions/{record_id}")
async def get_prediction_by_id(
    record_id: str,
    storage: PredictionStorage = Depends(get_prediction_storage),
):
    """
    获取指定预测记录的详细信息

    Args:
        record_id: 记录ID
        storage: 预测记录存储实例（依赖注入）

    Returns:
        dict: 预测记录详情
    """
    try:
        logger.info(f"收到获取预测记录详情请求: record_id={record_id}")

        # 加载所有记录并查找
        all_records = storage.load_records(limit=None)
        record = None
        for r in all_records:
            if r.prediction_id == record_id:
                record = r
                break

        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error_code": "RECORD_NOT_FOUND",
                    "error_message": f"记录 {record_id} 不存在",
                    "timestamp": datetime.now().isoformat(),
                },
            )

        # 转换为字典格式
        record_dict = record.model_dump()
        record_dict["created_at"] = record.created_at.isoformat()
        record_dict["updated_at"] = record.updated_at.isoformat()
        if record.generated_at:
            record_dict["generated_at"] = record.generated_at.isoformat()

        return {
            "success": True,
            "data": record_dict,
            "message": "获取成功",
            "timestamp": datetime.now().isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取预测记录详情失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "获取记录失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.delete("/predictions/{record_id}")
async def delete_prediction(
    record_id: str,
    storage: PredictionStorage = Depends(get_prediction_storage),
):
    """
    删除指定的预测记录

    Args:
        record_id: 记录ID
        storage: 预测记录存储实例（依赖注入）

    Returns:
        dict: 删除结果
    """
    try:
        logger.info(f"收到删除预测记录请求: record_id={record_id}")

        # 加载所有记录
        all_records = storage.load_records(limit=None)

        # 查找并删除
        found = False
        updated_records = []
        for r in all_records:
            if r.prediction_id == record_id:
                found = True
                continue  # 跳过该记录，实现删除
            updated_records.append(r)

        if not found:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "success": False,
                    "error_code": "RECORD_NOT_FOUND",
                    "error_message": f"记录 {record_id} 不存在",
                    "timestamp": datetime.now().isoformat(),
                },
            )

        # 保存更新后的记录列表
        storage._write_records(updated_records)

        return {
            "success": True,
            "data": {"record_id": record_id, "deleted": True},
            "message": "删除成功",
            "timestamp": datetime.now().isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除预测记录失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "删除记录失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.get("/stats")
async def get_stats(
    strategy: str | None = None,
    storage: PredictionStorage = Depends(get_prediction_storage),
):
    """
    获取预测统计信息

    Args:
        strategy: 筛选策略（可选）
        storage: 预测记录存储实例（依赖注入）

    Returns:
        dict: 预测统计
    """
    try:
        logger.info(f"收到获取预测统计请求: strategy={strategy}")

        # 加载所有记录
        all_records = storage.load_records(limit=None)

        # 筛选策略
        if strategy:
            all_records = [r for r in all_records if r.strategy == strategy]

        # 统计
        total_predictions = len(all_records)

        # 按策略分组统计
        strategy_stats = {}
        for record in all_records:
            strat = record.strategy
            if strat not in strategy_stats:
                strategy_stats[strat] = {"total": 0, "strategy": strat}
            strategy_stats[strat]["total"] += 1

        strategy_comparison = list(strategy_stats.values())

        return {
            "success": True,
            "data": {
                "total_predictions": total_predictions,
                "strategy_comparison": strategy_comparison,
            },
            "message": "获取成功",
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        logger.error(f"获取预测统计失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "获取统计失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


@router.get("/dashboard-stats")
async def get_dashboard_stats(
    prediction_storage: PredictionStorage = Depends(get_prediction_storage),
    drawing_storage: SSQStorage = Depends(get_ssq_storage),
):
    """
    获取仪表盘统计数据

    提供首页仪表盘所需的核心统计指标：
    - 总预测次数：所有历史预测记录总数
    - 今日预测次数：当天创建的预测记录数
    - 最新期号：数据库中最新的开奖期号
    - 数据更新时间：最新一期的数据创建时间

    Args:
        prediction_storage: 预测记录存储实例（依赖注入）
        drawing_storage: 开奖数据存储实例（依赖注入）

    Returns:
        dict: 仪表盘统计数据，包含：
            - total_predictions: 总预测次数
            - today_predictions: 今日预测次数
            - latest_period: 最新期号
            - last_update: 数据更新时间（ISO格式）

    Raises:
        HTTPException: 500 - 获取统计数据失败
    """
    try:
        logger.info("收到获取仪表盘统计数据请求")

        # 1. 获取所有预测记录
        all_predictions = prediction_storage.load_records(limit=None)
        total_predictions = len(all_predictions)

        # 2. 筛选今日预测记录
        today = datetime.now().date()
        today_predictions = sum(
            1 for record in all_predictions if record.created_at.date() == today
        )

        # 3. 获取最新期号
        latest_period = await drawing_storage.get_latest_period()
        if not latest_period:
            logger.warning("数据库中无开奖数据")
            latest_period = "暂无数据"

        # 4. 获取最新一期的开奖数据以获取更新时间
        last_update = None
        if latest_period != "暂无数据":
            latest_drawing = await drawing_storage.get_drawing_by_period(latest_period)
            if latest_drawing:
                # 使用开奖数据的创建时间作为最后更新时间
                last_update = datetime.combine(
                    latest_drawing.created_at, datetime.min.time()
                ).isoformat()
            else:
                last_update = datetime.now().isoformat()
        else:
            last_update = datetime.now().isoformat()

        logger.info(
            f"仪表盘统计: 总预测={total_predictions}, 今日预测={today_predictions}, "
            f"最新期号={latest_period}, 更新时间={last_update}"
        )

        return {
            "success": True,
            "data": {
                "total_predictions": total_predictions,
                "today_predictions": today_predictions,
                "latest_period": latest_period,
                "last_update": last_update,
            },
            "message": "获取成功",
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        logger.error(f"获取仪表盘统计数据失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": "获取统计数据失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


__all__ = ["router"]
