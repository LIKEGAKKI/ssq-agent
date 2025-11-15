"""
分析接口路由

提供数据分析相关的 API 接口:
- POST /analysis/report - 综合分析报告
- POST /analysis/frequency - 频率分析
- POST /analysis/missing - 遗漏分析
- POST /analysis/odd-even - 奇偶比分析
- POST /analysis/sum-value - 和值分析
- POST /analysis/zone - 区间分布分析
"""

from datetime import datetime
from typing import Any, Callable

from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies import get_analyzer, get_ssq_storage
from src.core.analyzer import SSQAnalyzer
from src.data.storage import SSQStorage
from src.utils.logger import get_logger

# 创建路由
router = APIRouter(prefix="/analysis", tags=["分析"])

# 模块日志
logger = get_logger("api.routes.analysis", "api")


# ==================== 公共辅助函数 ====================


async def _execute_analysis(
    analysis_type: str,
    period: int,
    storage: SSQStorage,
    analyzer: SSQAnalyzer,
    analysis_func: Callable,
) -> dict[str, Any]:
    """
    执行分析的通用函数

    Args:
        analysis_type: 分析类型（用于日志）
        period: 分析周期
        storage: 存储实例
        analyzer: 分析器实例
        analysis_func: 分析函数

    Returns:
        dict: 分析结果

    Raises:
        HTTPException: 参数错误或分析失败
    """
    try:
        # 参数验证
        if period < 10 or period > 1000:
            raise ValueError("分析周期必须在 10-1000 之间")

        logger.info(f"收到{analysis_type}请求: period={period}")

        # 获取历史数据
        drawings = await storage.get_latest_drawings(limit=period)
        if not drawings:
            raise ValueError("历史数据不足")

        # 执行分析
        result = await analysis_func(drawings, period)

        # 转换为字典格式
        result_dict = result.model_dump()

        return {
            "success": True,
            "data": result_dict,
            "message": "分析成功",
            "timestamp": datetime.now().isoformat(),
        }

    except ValueError as e:
        logger.error(f"{analysis_type}参数错误: {str(e)}")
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
        logger.error(f"{analysis_type}失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "error_message": f"{analysis_type}失败",
                "timestamp": datetime.now().isoformat(),
            },
        )


# ==================== 路由端点 ====================


@router.post("/report")
async def generate_report(
    period: int = 100,
    storage: SSQStorage = Depends(get_ssq_storage),
    analyzer: SSQAnalyzer = Depends(get_analyzer),
):
    """生成综合分析报告"""

    async def analysis_func(drawings, period):
        return await analyzer.generate_report(drawings, period=period)

    return await _execute_analysis("综合分析", period, storage, analyzer, analysis_func)


@router.post("/frequency")
async def analyze_frequency(
    period: int = 100,
    storage: SSQStorage = Depends(get_ssq_storage),
    analyzer: SSQAnalyzer = Depends(get_analyzer),
):
    """频率分析"""

    async def analysis_func(drawings, period):
        return await analyzer.analyze_frequency(drawings, period=period)

    return await _execute_analysis("频率分析", period, storage, analyzer, analysis_func)


@router.post("/missing")
async def analyze_missing(
    period: int = 100,
    storage: SSQStorage = Depends(get_ssq_storage),
    analyzer: SSQAnalyzer = Depends(get_analyzer),
):
    """遗漏值分析"""

    async def analysis_func(drawings, period):
        return await analyzer.analyze_missing(drawings)

    return await _execute_analysis("遗漏值分析", period, storage, analyzer, analysis_func)


@router.post("/odd-even")
async def analyze_odd_even(
    period: int = 100,
    storage: SSQStorage = Depends(get_ssq_storage),
    analyzer: SSQAnalyzer = Depends(get_analyzer),
):
    """奇偶比分析"""

    async def analysis_func(drawings, period):
        return await analyzer.analyze_odd_even(drawings)

    return await _execute_analysis("奇偶比分析", period, storage, analyzer, analysis_func)


@router.post("/sum-value")
async def analyze_sum_value(
    period: int = 100,
    storage: SSQStorage = Depends(get_ssq_storage),
    analyzer: SSQAnalyzer = Depends(get_analyzer),
):
    """和值分析"""

    async def analysis_func(drawings, period):
        return await analyzer.analyze_sum_value(drawings)

    return await _execute_analysis("和值分析", period, storage, analyzer, analysis_func)


@router.post("/zone")
async def analyze_zone(
    period: int = 100,
    storage: SSQStorage = Depends(get_ssq_storage),
    analyzer: SSQAnalyzer = Depends(get_analyzer),
):
    """区间分布分析"""

    async def analysis_func(drawings, period):
        return await analyzer.analyze_zone(drawings)

    return await _execute_analysis(
        "区间分布分析", period, storage, analyzer, analysis_func
    )


__all__ = ["router"]
