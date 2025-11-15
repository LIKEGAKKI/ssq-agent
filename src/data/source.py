"""
数据源配置模块

定义双色球数据源及其解析策略：
- 中国福利彩票官网（主数据源）
- 500彩票网（备用数据源）
- 数据源切换机制
"""

from typing import Literal

from pydantic import BaseModel, Field


class DataSource(BaseModel):
    """数据源配置"""

    name: str = Field(
        ...,
        description="数据源名称",
    )

    url: str = Field(
        ...,
        description="数据源 URL（支持占位符）",
    )

    enabled: bool = Field(
        default=True,
        description="是否启用该数据源",
    )

    priority: int = Field(
        default=0,
        description="优先级，数字越小优先级越高",
        ge=0,
        le=100,
    )

    source_type: Literal["json", "html"] = Field(
        default="json",
        description="数据格式：json 或 html",
    )

    headers: dict[str, str] = Field(
        default_factory=dict,
        description="请求头",
    )

    timeout: int = Field(
        default=30,
        description="超时时间（秒）",
        ge=5,
        le=120,
    )

    description: str = Field(
        default="",
        description="数据源描述",
    )


# 中国福利彩票官网（主数据源）
CWL_OFFICIAL = DataSource(
    name="cwl",
    url="https://www.cwl.gov.cn/cwl_admin/front/cwlkj/search/kjxx/findDrawNotice",
    enabled=True,
    priority=0,
    source_type="json",
    headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Referer": "https://www.cwl.gov.cn/",
        "Accept": "application/json, text/plain, */*",
    },
    timeout=30,
    description="中国福利彩票官网 JSON API（主数据源）",
)

# 500彩票网（备用数据源）
CP500_SOURCE = DataSource(
    name="500cp",
    url="https://datachart.500.com/ssq/history/newinc/history.php",
    enabled=True,
    priority=1,
    source_type="html",
    headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Referer": "https://datachart.500.com/ssq/",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    },
    timeout=20,
    description="500彩票网历史数据（备用数据源）",
)


class DataSourceManager:
    """数据源管理器"""

    def __init__(self, sources: list[DataSource] | None = None):
        """
        初始化数据源管理器

        Args:
            sources: 数据源列表，默认使用预定义的数据源
        """
        if sources is None:
            # 默认使用预定义的数据源
            self.sources = [CWL_OFFICIAL, CP500_SOURCE]
        else:
            self.sources = sources

        # 按优先级排序
        self.sources.sort(key=lambda x: x.priority)

    def get_enabled_sources(self) -> list[DataSource]:
        """
        获取所有启用的数据源

        Returns:
            list[DataSource]: 启用的数据源列表（按优先级排序）
        """
        return [source for source in self.sources if source.enabled]

    def get_source_by_name(self, name: str) -> DataSource | None:
        """
        根据名称获取数据源

        Args:
            name: 数据源名称

        Returns:
            DataSource | None: 找到的数据源，不存在返回 None
        """
        for source in self.sources:
            if source.name == name:
                return source
        return None

    def get_primary_source(self) -> DataSource | None:
        """
        获取主数据源（优先级最高的启用数据源）

        Returns:
            DataSource | None: 主数据源，无可用数据源返回 None
        """
        enabled_sources = self.get_enabled_sources()
        return enabled_sources[0] if enabled_sources else None

    def get_fallback_sources(self) -> list[DataSource]:
        """
        获取备用数据源列表（除主数据源外的其他启用数据源）

        Returns:
            list[DataSource]: 备用数据源列表
        """
        enabled_sources = self.get_enabled_sources()
        return enabled_sources[1:] if len(enabled_sources) > 1 else []

    def enable_source(self, name: str) -> bool:
        """
        启用指定数据源

        Args:
            name: 数据源名称

        Returns:
            bool: 是否成功启用
        """
        source = self.get_source_by_name(name)
        if source:
            source.enabled = True
            return True
        return False

    def disable_source(self, name: str) -> bool:
        """
        禁用指定数据源

        Args:
            name: 数据源名称

        Returns:
            bool: 是否成功禁用
        """
        source = self.get_source_by_name(name)
        if source:
            source.enabled = False
            return True
        return False

    def add_source(self, source: DataSource) -> None:
        """
        添加新数据源

        Args:
            source: 数据源配置
        """
        # 检查是否已存在同名数据源
        existing = self.get_source_by_name(source.name)
        if existing:
            # 替换已有数据源
            self.sources = [s for s in self.sources if s.name != source.name]

        self.sources.append(source)
        # 重新排序
        self.sources.sort(key=lambda x: x.priority)


# 全局数据源管理器实例
data_source_manager = DataSourceManager()


__all__ = [
    "DataSource",
    "DataSourceManager",
    "CWL_OFFICIAL",
    "CP500_SOURCE",
    "data_source_manager",
]
