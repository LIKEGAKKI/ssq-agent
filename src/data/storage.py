"""
数据存储增强模块

封装数据库和文件存储操作：
- SSQStorage: 开奖数据的 CRUD 操作（基于 SQLite）
- PredictionStorage: 预测记录的 JSON 文件存储
"""

import json
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

from src.data.database import db_session, get_db_connection
from src.data.models.basic import SSQDrawing
from src.data.models.prediction import PredictionRecord
from src.utils.config import settings
from src.utils.logger import get_logger

# 模块专用日志
logger = get_logger("storage", "storage")


class SSQStorage:
    """双色球开奖数据存储管理"""

    def __init__(self, db_path: str | Path | None = None):
        """
        初始化存储管理器

        Args:
            db_path: 数据库文件路径，默认从配置读取
        """
        if db_path is None:
            self.db_path = settings.database.database_file
        else:
            self.db_path = Path(db_path)

    async def save_drawings(self, drawings: list[SSQDrawing]) -> int:
        """
        批量保存开奖数据（自动去重）

        Args:
            drawings: 开奖数据列表

        Returns:
            int: 实际插入的数量
        """
        if not drawings:
            logger.warning("没有数据需要保存")
            return 0

        inserted_count = 0

        with db_session(self.db_path) as conn:
            for drawing in drawings:
                try:
                    # 检查期号是否已存在
                    if await self.check_period_exists(drawing.period):
                        logger.debug(f"期号 {drawing.period} 已存在，跳过")
                        continue

                    # 插入数据
                    cursor = conn.cursor()
                    data = drawing.to_dict_for_storage()

                    insert_sql = """
                    INSERT INTO drawings (
                        period, draw_date, red_ball_1, red_ball_2, red_ball_3,
                        red_ball_4, red_ball_5, red_ball_6, blue_ball,
                        sales_amount, prize_pool, data_source, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """

                    values = (
                        data["period"],
                        data["draw_date"],
                        data["red_ball_1"],
                        data["red_ball_2"],
                        data["red_ball_3"],
                        data["red_ball_4"],
                        data["red_ball_5"],
                        data["red_ball_6"],
                        data["blue_ball"],
                        data.get("sales_amount"),
                        data.get("prize_pool"),
                        data.get("data_source", "cwl"),
                        data["created_at"],
                    )

                    cursor.execute(insert_sql, values)
                    inserted_count += 1

                    logger.debug(f"插入期号 {drawing.period} 成功")

                except sqlite3.IntegrityError:
                    logger.debug(f"期号 {drawing.period} 已存在（数据库约束）")
                    continue
                except Exception as e:
                    logger.error(f"插入期号 {drawing.period} 失败: {e}")
                    continue

        logger.info(f"批量保存完成：总数 {len(drawings)}，成功插入 {inserted_count}")
        return inserted_count

    async def get_latest_drawings(self, limit: int = 100) -> list[SSQDrawing]:
        """
        获取最新 N 期数据

        Args:
            limit: 获取数量

        Returns:
            list[SSQDrawing]: 开奖数据列表
        """
        conn = get_db_connection(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM drawings ORDER BY period DESC LIMIT ?",
                (limit,),
            )
            rows = cursor.fetchall()

            drawings = []
            for row in rows:
                try:
                    drawing = SSQDrawing.from_dict(dict(row))
                    drawings.append(drawing)
                except Exception as e:
                    logger.error(f"解析数据失败: {e}")
                    continue

            return drawings

        finally:
            conn.close()

    async def get_drawing_by_period(self, period: str) -> SSQDrawing | None:
        """
        根据期号查询开奖数据

        Args:
            period: 期号

        Returns:
            SSQDrawing | None: 开奖数据，不存在返回 None
        """
        conn = get_db_connection(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM drawings WHERE period = ?", (period,))
            row = cursor.fetchone()

            if row:
                return SSQDrawing.from_dict(dict(row))
            return None

        finally:
            conn.close()

    async def get_drawings_by_date_range(
        self, start_date: date, end_date: date
    ) -> list[SSQDrawing]:
        """
        根据日期范围查询开奖数据

        Args:
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            list[SSQDrawing]: 开奖数据列表
        """
        conn = get_db_connection(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM drawings
                WHERE draw_date BETWEEN ? AND ?
                ORDER BY draw_date DESC
                """,
                (start_date.isoformat(), end_date.isoformat()),
            )
            rows = cursor.fetchall()

            drawings = []
            for row in rows:
                try:
                    drawing = SSQDrawing.from_dict(dict(row))
                    drawings.append(drawing)
                except Exception as e:
                    logger.error(f"解析数据失败: {e}")
                    continue

            return drawings

        finally:
            conn.close()

    async def count_drawings(self) -> int:
        """
        统计数据库中的开奖记录总数

        Returns:
            int: 记录总数
        """
        conn = get_db_connection(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM drawings")
            count = cursor.fetchone()[0]
            return count

        finally:
            conn.close()

    async def get_latest_period(self) -> str | None:
        """
        获取数据库中的最新期号

        Returns:
            str | None: 最新期号，数据库为空返回 None
        """
        conn = get_db_connection(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT period FROM drawings ORDER BY period DESC LIMIT 1")
            row = cursor.fetchone()

            if row:
                return row[0]
            return None

        finally:
            conn.close()

    async def check_period_exists(self, period: str) -> bool:
        """
        检查指定期号是否已存在

        Args:
            period: 期号

        Returns:
            bool: 是否存在
        """
        conn = get_db_connection(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM drawings WHERE period = ?", (period,)
            )
            count = cursor.fetchone()[0]
            return count > 0

        finally:
            conn.close()

    async def get_all_periods(self) -> list[str]:
        """
        获取所有期号列表（升序排列）

        Returns:
            list[str]: 期号列表
        """
        conn = get_db_connection(self.db_path)

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT period FROM drawings ORDER BY period ASC")
            rows = cursor.fetchall()

            return [row[0] for row in rows]

        finally:
            conn.close()


class PredictionStorage:
    """预测记录存储管理（基于 JSON 文件）"""

    def __init__(self, file_path: str | Path | None = None):
        """
        初始化预测记录存储

        Args:
            file_path: JSON 文件路径，默认为 data/predictions/records.json
        """
        if file_path is None:
            self.file_path = Path("data/predictions/records.json")
        else:
            self.file_path = Path(file_path)

        # 确保目录存在
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        # 如果文件不存在，创建空文件
        if not self.file_path.exists():
            self._write_records([])

    def save_record(self, record: PredictionRecord) -> None:
        """
        保存预测记录

        Args:
            record: 预测记录
        """
        # 读取现有记录
        records = self.load_records(limit=None)

        # 检查是否已存在相同期号的记录
        existing_index = None
        for i, r in enumerate(records):
            if r.target_period == record.target_period:
                existing_index = i
                break

        if existing_index is not None:
            # 更新已有记录
            records[existing_index] = record
            logger.info(f"更新预测记录：期号 {record.target_period}")
        else:
            # 添加新记录
            records.append(record)
            logger.info(f"保存新预测记录：期号 {record.target_period}")

        # 写入文件
        self._write_records(records)

    def load_records(self, limit: int | None = 50) -> list[PredictionRecord]:
        """
        加载预测记录

        Args:
            limit: 加载数量限制，None 表示加载全部

        Returns:
            list[PredictionRecord]: 预测记录列表
        """
        if not self.file_path.exists():
            return []

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            records = []
            for item in data:
                try:
                    record = PredictionRecord(**item)
                    records.append(record)
                except Exception as e:
                    logger.warning(f"解析预测记录失败: {e}")
                    continue

            # 按创建时间倒序排列
            records.sort(key=lambda x: x.created_at, reverse=True)

            # 限制数量
            if limit is not None:
                records = records[:limit]

            return records

        except json.JSONDecodeError as e:
            logger.error(f"JSON 文件格式错误: {e}")
            return []
        except Exception as e:
            logger.error(f"加载预测记录失败: {e}")
            return []

    def _write_records(self, records: list[PredictionRecord]) -> None:
        """
        写入预测记录到 JSON 文件

        Args:
            records: 预测记录列表
        """
        try:
            # 转换为字典列表
            data = [record.model_dump() for record in records]

            # 写入文件（格式化 JSON）
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)

        except Exception as e:
            logger.error(f"写入预测记录失败: {e}")
            raise


__all__ = ["SSQStorage", "PredictionStorage"]
