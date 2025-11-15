"""
API响应帮助函数

提供统一的成功和错误响应格式
"""

from datetime import datetime


def success_response(data: dict, message: str = "操作成功") -> dict:
    """
    生成成功响应

    Args:
        data: 响应数据
        message: 提示信息

    Returns:
        dict: 成功响应
    """
    return {
        "success": True,
        "data": data,
        "message": message,
        "timestamp": datetime.now().isoformat(),
    }


def error_detail(
    error_code: str, error_message: str, detail: dict | None = None
) -> dict:
    """
    生成错误详情

    Args:
        error_code: 错误码
        error_message: 错误消息
        detail: 详细信息

    Returns:
        dict: 错误详情
    """
    result = {
        "success": False,
        "error_code": error_code,
        "error_message": error_message,
        "timestamp": datetime.now().isoformat(),
    }
    if detail:
        result["detail"] = detail
    return result


__all__ = ["success_response", "error_detail"]
