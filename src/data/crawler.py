"""
双色球数据爬虫模块

实现异步数据爬取功能：
- 从多个数据源获取历史开奖数据
- 支持全量爬取、增量更新、指定期数查询
- 自动解析、验证和容错处理
"""

import asyncio
from datetime import date
from typing import Any

import httpx
from bs4 import BeautifulSoup

from src.data.models.basic import SSQDrawing, SSQNumbers
from src.data.source import DataSource, data_source_manager
from src.utils.logger import get_logger

# 模块专用日志
logger = get_logger("crawler", "crawler")


class SSQCrawler:
    """双色球数据爬虫"""

    def __init__(
        self,
        data_sources: list[DataSource] | None = None,
        request_delay: float = 1.0,
    ):
        """
        初始化爬虫

        Args:
            data_sources: 数据源列表，默认使用全局数据源管理器
            request_delay: 请求间隔（秒），避免频繁请求
        """
        if data_sources is None:
            self.data_sources = data_source_manager.get_enabled_sources()
        else:
            self.data_sources = data_sources

        self.request_delay = request_delay
        self.client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "SSQCrawler":
        """异步上下文管理器入口"""
        self.client = httpx.AsyncClient()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """异步上下文管理器出口"""
        if self.client:
            await self.client.aclose()

    async def fetch_latest_drawings(self, limit: int = 100) -> list[SSQDrawing]:
        """
        获取最新 N 期开奖数据

        Args:
            limit: 获取记录数量

        Returns:
            list[SSQDrawing]: 开奖数据列表
        """
        logger.info(f"开始获取最新 {limit} 期开奖数据")

        for source in self.data_sources:
            try:
                logger.info(f"尝试使用数据源: {source.name} ({source.description})")

                if source.source_type == "json":
                    drawings = await self._fetch_from_json_api(source, limit)
                else:
                    drawings = await self._fetch_from_html(source, limit)

                if drawings:
                    logger.info(
                        f"成功从 {source.name} 获取 {len(drawings)} 期数据"
                    )
                    return drawings

            except Exception as e:
                logger.warning(f"数据源 {source.name} 失败: {e}")
                continue

        logger.error("所有数据源均失败")
        return []

    async def fetch_all_drawings(self) -> list[SSQDrawing]:
        """
        全量爬取所有历史数据（从第一期到最新期）

        Returns:
            list[SSQDrawing]: 所有历史开奖数据
        """
        logger.info("开始全量爬取历史数据")
        # 双色球从 2003 年开始，累计已有 3000+ 期
        # 使用较大的 limit 确保获取所有数据
        return await self.fetch_latest_drawings(limit=5000)

    async def fetch_drawing_by_period(self, period: str) -> SSQDrawing | None:
        """
        获取指定期号的开奖数据

        Args:
            period: 期号，如 "2024001"

        Returns:
            SSQDrawing | None: 开奖数据，不存在返回 None
        """
        logger.info(f"查询期号 {period} 的开奖数据")

        # 先获取最新 500 期数据，查找指定期号
        recent_drawings = await self.fetch_latest_drawings(limit=500)

        for drawing in recent_drawings:
            if drawing.period == period:
                logger.info(f"找到期号 {period} 的数据")
                return drawing

        logger.warning(f"未找到期号 {period} 的数据")
        return None

    async def _fetch_from_json_api(
        self, source: DataSource, limit: int
    ) -> list[SSQDrawing]:
        """
        从 JSON API 获取数据（中国福利彩票官网）

        Args:
            source: 数据源配置
            limit: 获取数量

        Returns:
            list[SSQDrawing]: 开奖数据列表
        """
        if not self.client:
            raise RuntimeError("HTTP 客户端未初始化")

        # 构建请求参数
        params = {"name": "ssq", "issueCount": str(limit)}

        # 发送请求（带重试机制）
        html_content = await self._fetch_with_retry(
            source.url, params=params, headers=source.headers, timeout=source.timeout
        )

        if not html_content:
            return []

        # 解析 JSON 响应
        try:
            import json

            data = json.loads(html_content)

            # 提取开奖数据
            if "result" not in data or not isinstance(data["result"], list):
                logger.error("JSON 格式错误：缺少 result 字段")
                return []

            drawings = []
            for item in data["result"]:
                try:
                    drawing = self._parse_json_item(item, source.name)
                    if self._validate_drawing(drawing):
                        drawings.append(drawing)
                except Exception as e:
                    logger.warning(f"解析数据失败: {e}, 数据: {item}")
                    continue

            return drawings

        except json.JSONDecodeError as e:
            logger.error(f"JSON 解析失败: {e}")
            return []

    async def _fetch_from_html(
        self, source: DataSource, limit: int
    ) -> list[SSQDrawing]:
        """
        从 HTML 页面获取数据（500彩票网）

        Args:
            source: 数据源配置
            limit: 获取数量

        Returns:
            list[SSQDrawing]: 开奖数据列表
        """
        if not self.client:
            raise RuntimeError("HTTP 客户端未初始化")

        # 发送请求
        html_content = await self._fetch_with_retry(
            source.url, headers=source.headers, timeout=source.timeout
        )

        if not html_content:
            return []

        # 解析 HTML
        return self._parse_html(html_content, source.name)

    async def _fetch_with_retry(
        self,
        url: str,
        params: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
        timeout: int = 30,
        max_retries: int = 3,
    ) -> str:
        """
        带重试机制的 HTTP 请求

        Args:
            url: 请求 URL
            params: 查询参数
            headers: 请求头
            timeout: 超时时间
            max_retries: 最大重试次数

        Returns:
            str: 响应内容
        """
        if not self.client:
            raise RuntimeError("HTTP 客户端未初始化")

        for attempt in range(max_retries):
            try:
                response = await self.client.get(
                    url, params=params, headers=headers, timeout=timeout
                )
                response.raise_for_status()

                # 请求成功，返回内容
                return response.text

            except httpx.HTTPError as e:
                logger.warning(f"请求失败 (尝试 {attempt + 1}/{max_retries}): {e}")

                if attempt < max_retries - 1:
                    # 指数退避
                    delay = 2**attempt
                    logger.info(f"等待 {delay} 秒后重试...")
                    await asyncio.sleep(delay)
                else:
                    logger.error(f"请求失败，已达最大重试次数: {url}")
                    raise

        return ""

    def _parse_json_item(self, item: dict[str, Any], source_name: str) -> SSQDrawing:
        """
        解析 JSON API 返回的单条数据

        Args:
            item: JSON 数据项
            source_name: 数据源名称

        Returns:
            SSQDrawing: 开奖数据对象
        """
        # 期号
        period = item["code"]

        # 开奖日期（需要去除星期几，如 "2025-11-11(二)" -> "2025-11-11"）
        draw_date_str = item["date"]
        # 如果包含括号，去除括号及后面的内容
        if "(" in draw_date_str:
            draw_date_str = draw_date_str.split("(")[0]
        draw_date = date.fromisoformat(draw_date_str)

        # 红球（字符串，逗号分隔）
        red_str = item["red"]
        red_balls = [int(x) for x in red_str.split(",")]

        # 蓝球
        blue_ball = int(item["blue"])

        # 构建 SSQNumbers
        numbers = SSQNumbers(red_balls=red_balls, blue_ball=blue_ball)

        # 可选字段
        sales_amount = item.get("sales")
        prize_pool = item.get("poolmoney")

        return SSQDrawing(
            period=period,
            draw_date=draw_date,
            numbers=numbers,
            sales_amount=int(sales_amount) if sales_amount else None,
            prize_pool=int(prize_pool) if prize_pool else None,
            data_source=source_name,
        )

    def _parse_html(self, html_content: str, source_name: str) -> list[SSQDrawing]:
        """
        解析 HTML 页面提取开奖数据（500彩票网）

        Args:
            html_content: HTML 内容
            source_name: 数据源名称

        Returns:
            list[SSQDrawing]: 开奖数据列表
        """
        soup = BeautifulSoup(html_content, "lxml")
        drawings = []

        # 查找数据表格
        table = soup.find("table", class_="kjtable")
        if not table:
            logger.warning("未找到开奖数据表格")
            return []

        # 遍历表格行（跳过表头）
        rows = table.find_all("tr")[1:]  # type: ignore

        for row in rows:
            try:
                cols = row.find_all("td")
                if len(cols) < 10:
                    continue

                # 解析数据
                period = cols[0].text.strip()
                red_balls = [int(cols[i].text.strip()) for i in range(1, 7)]
                blue_ball = int(cols[7].text.strip())

                # 开奖日期（可能在不同位置，需要适配）
                date_str = cols[8].text.strip()
                draw_date = date.fromisoformat(date_str)

                numbers = SSQNumbers(red_balls=red_balls, blue_ball=blue_ball)

                drawing = SSQDrawing(
                    period=period,
                    draw_date=draw_date,
                    numbers=numbers,
                    data_source=source_name,
                )

                if self._validate_drawing(drawing):
                    drawings.append(drawing)

            except Exception as e:
                logger.warning(f"解析行数据失败: {e}")
                continue

        return drawings

    def _validate_drawing(self, drawing: SSQDrawing) -> bool:
        """
        验证开奖数据的合法性

        Args:
            drawing: 开奖数据

        Returns:
            bool: 是否合法
        """
        try:
            # Pydantic 模型已自动验证，这里做额外检查

            # 检查期号格式
            if len(drawing.period) != 7:
                logger.warning(f"期号格式错误: {drawing.period}")
                return False

            # 检查红球数量和范围
            if len(drawing.numbers.red_balls) != 6:
                logger.warning(f"红球数量错误: {drawing.numbers.red_balls}")
                return False

            # 检查红球是否有重复
            if len(set(drawing.numbers.red_balls)) != 6:
                logger.warning(f"红球有重复: {drawing.numbers.red_balls}")
                return False

            # 检查蓝球范围
            if not (1 <= drawing.numbers.blue_ball <= 16):
                logger.warning(f"蓝球超出范围: {drawing.numbers.blue_ball}")
                return False

            return True

        except Exception as e:
            logger.warning(f"验证失败: {e}")
            return False


__all__ = ["SSQCrawler"]
