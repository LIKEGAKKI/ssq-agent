"""
SQLite 数据库管理模块

提供数据库初始化、连接管理和基本操作：
- init_database(): 初始化数据库表结构
- get_db_connection(): 获取数据库连接
- close_db_connection(): 关闭数据库连接
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Generator

from src.utils.config import settings
from src.utils.logger import get_logger

# 模块专用日志
logger = get_logger("database", "database")

# 数据库表结构定义
CREATE_DRAWINGS_TABLE = """
CREATE TABLE IF NOT EXISTS drawings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period TEXT NOT NULL UNIQUE,
    draw_date TEXT NOT NULL,
    red_ball_1 INTEGER NOT NULL,
    red_ball_2 INTEGER NOT NULL,
    red_ball_3 INTEGER NOT NULL,
    red_ball_4 INTEGER NOT NULL,
    red_ball_5 INTEGER NOT NULL,
    red_ball_6 INTEGER NOT NULL,
    blue_ball INTEGER NOT NULL,
    sales_amount INTEGER,
    prize_pool INTEGER,
    data_source TEXT DEFAULT 'cwl',
    created_at TEXT NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

# 创建索引
CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_period ON drawings(period);",
    "CREATE INDEX IF NOT EXISTS idx_draw_date ON drawings(draw_date);",
    "CREATE INDEX IF NOT EXISTS idx_data_source ON drawings(data_source);",
]


def init_database(db_path: str | Path | None = None) -> None:
    """
    初始化数据库

    Args:
        db_path: 数据库文件路径，默认从配置读取
    """
    # 使用配置中的数据库路径
    if db_path is None:
        db_path = settings.database.database_file

    # 确保数据库目录存在
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)

    logger.info(f"初始化数据库: {db_file.absolute()}")

    try:
        # 创建数据库连接
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()

        # 创建 drawings 表
        cursor.execute(CREATE_DRAWINGS_TABLE)
        logger.info("创建 drawings 表成功")

        # 创建索引
        for index_sql in CREATE_INDEXES:
            cursor.execute(index_sql)
        logger.info(f"创建 {len(CREATE_INDEXES)} 个索引成功")

        # 提交事务
        conn.commit()

        # 验证表是否创建成功
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='drawings';"
        )
        if cursor.fetchone():
            logger.info("数据库初始化完成")
        else:
            logger.error("数据库表创建失败")

        # 关闭连接
        cursor.close()
        conn.close()

    except sqlite3.Error as e:
        logger.error(f"数据库初始化失败: {e}")
        raise


def get_db_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    """
    获取数据库连接

    Args:
        db_path: 数据库文件路径，默认从配置读取

    Returns:
        sqlite3.Connection: 数据库连接对象
    """
    if db_path is None:
        db_path = settings.database.database_file

    try:
        conn = sqlite3.connect(db_path)
        # 启用外键约束
        conn.execute("PRAGMA foreign_keys = ON;")
        # 设置行工厂，返回字典格式
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as e:
        logger.error(f"数据库连接失败: {e}")
        raise


def close_db_connection(conn: sqlite3.Connection) -> None:
    """
    关闭数据库连接

    Args:
        conn: 数据库连接对象
    """
    if conn:
        try:
            conn.close()
            logger.debug("数据库连接已关闭")
        except sqlite3.Error as e:
            logger.error(f"关闭数据库连接失败: {e}")


@contextmanager
def db_session(
    db_path: str | Path | None = None,
) -> Generator[sqlite3.Connection, None, None]:
    """
    数据库会话上下文管理器

    使用方式:
        with db_session() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM drawings")
            results = cursor.fetchall()

    Args:
        db_path: 数据库文件路径，默认从配置读取

    Yields:
        sqlite3.Connection: 数据库连接对象
    """
    conn = get_db_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"数据库操作失败，事务回滚: {e}")
        raise
    finally:
        close_db_connection(conn)


def insert_drawing(conn: sqlite3.Connection, drawing_data: dict[str, Any]) -> int:
    """
    插入一条开奖记录

    Args:
        conn: 数据库连接
        drawing_data: 开奖数据字典（来自 SSQDrawing.to_dict_for_storage()）

    Returns:
        int: 插入记录的 ID
    """
    cursor = conn.cursor()

    insert_sql = """
    INSERT INTO drawings (
        period, draw_date, red_ball_1, red_ball_2, red_ball_3,
        red_ball_4, red_ball_5, red_ball_6, blue_ball,
        sales_amount, prize_pool, data_source, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        drawing_data["period"],
        drawing_data["draw_date"],
        drawing_data["red_ball_1"],
        drawing_data["red_ball_2"],
        drawing_data["red_ball_3"],
        drawing_data["red_ball_4"],
        drawing_data["red_ball_5"],
        drawing_data["red_ball_6"],
        drawing_data["blue_ball"],
        drawing_data.get("sales_amount"),
        drawing_data.get("prize_pool"),
        drawing_data.get("data_source", "cwl"),
        drawing_data["created_at"],
    )

    cursor.execute(insert_sql, values)
    return cursor.lastrowid


def get_drawing_by_period(conn: sqlite3.Connection, period: str) -> dict | None:
    """
    根据期号查询开奖记录

    Args:
        conn: 数据库连接
        period: 期号

    Returns:
        dict | None: 开奖记录字典，不存在返回 None
    """
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM drawings WHERE period = ?", (period,))
    row = cursor.fetchone()

    if row:
        return dict(row)
    return None


def get_latest_drawings(conn: sqlite3.Connection, limit: int = 100) -> list[dict]:
    """
    获取最新的 N 期开奖记录

    Args:
        conn: 数据库连接
        limit: 获取记录数量

    Returns:
        list[dict]: 开奖记录列表
    """
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM drawings ORDER BY period DESC LIMIT ?",
        (limit,),
    )
    rows = cursor.fetchall()
    return [dict(row) for row in rows]


def get_drawings_count(conn: sqlite3.Connection) -> int:
    """
    获取数据库中的开奖记录总数

    Args:
        conn: 数据库连接

    Returns:
        int: 记录总数
    """
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM drawings")
    return cursor.fetchone()[0]


__all__ = [
    "init_database",
    "get_db_connection",
    "close_db_connection",
    "db_session",
    "insert_drawing",
    "get_drawing_by_period",
    "get_latest_drawings",
    "get_drawings_count",
]
