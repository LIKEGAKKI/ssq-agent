"""
配置管理模块

使用 pydantic-settings 从环境变量加载配置
配置项分类管理，支持类型验证
"""

from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    """应用配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(
        default="ssq-agent",
        description="应用名称",
    )

    app_version: str = Field(
        default="0.1.0",
        description="应用版本",
    )

    debug: bool = Field(
        default=False,
        description="调试模式",
    )

    log_level: str = Field(
        default="INFO",
        description="日志级别",
    )

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """验证日志级别"""
        allowed_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        v_upper = v.upper()
        if v_upper not in allowed_levels:
            raise ValueError(f"日志级别必须是以下之一: {', '.join(allowed_levels)}")
        return v_upper


class DatabaseConfig(BaseSettings):
    """数据库配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_path: str = Field(
        default="data/drawings/ssq.db",
        description="SQLite 数据库文件路径",
    )

    @property
    def database_file(self) -> Path:
        """返回数据库文件的 Path 对象"""
        return Path(self.database_path)

    def ensure_database_dir(self) -> None:
        """确保数据库目录存在"""
        self.database_file.parent.mkdir(parents=True, exist_ok=True)


class LLMConfig(BaseSettings):
    """LLM 配置 - 支持统一的 LLM_ 前缀环境变量"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # 统一配置（支持所有 OpenAI 兼容的供应商）
    llm_api_key: str | None = Field(
        default=None,
        description="LLM API Key（必填）",
    )

    llm_base_url: str = Field(
        default="https://open.bigmodel.cn/api/paas/v4/",
        description="LLM API Base URL",
    )

    llm_model: str = Field(
        default="glm-4-flash",
        description="模型名称",
    )

    llm_temperature: float = Field(
        default=0.7,
        description="温度参数（0-1），越高越随机",
        ge=0.0,
        le=2.0,
    )

    llm_max_tokens: int = Field(
        default=2000,
        description="最大生成 Token 数",
        ge=1,
        le=8000,
    )

    llm_timeout: int = Field(
        default=30,
        description="请求超时时间（秒）",
        ge=1,
        le=120,
    )

    llm_max_retries: int = Field(
        default=3,
        description="最大重试次数",
        ge=0,
        le=10,
    )

    # 保留供应商字段用于日志记录（可选）
    llm_provider: str = Field(
        default="openai-compatible",
        description="LLM 供应商名称（仅用于日志）",
    )

    def get_api_key(self) -> str:
        """获取 API Key"""
        if not self.llm_api_key:
            raise ValueError(
                "未配置 LLM_API_KEY 环境变量。请在 .env 文件中设置 LLM_API_KEY"
            )
        return self.llm_api_key

    def get_base_url(self) -> str:
        """获取 Base URL"""
        return self.llm_base_url


class APIConfig(BaseSettings):
    """API 服务配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    api_host: str = Field(
        default="0.0.0.0",
        description="API 服务主机地址",
    )

    api_port: int = Field(
        default=8000,
        description="API 服务端口",
        ge=1,
        le=65535,
    )

    api_reload: bool = Field(
        default=False,
        description="是否启用热重载（开发模式）",
    )


class CrawlerConfig(BaseSettings):
    """爬虫配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    crawler_user_agent: str = Field(
        default="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
        description="User-Agent",
    )

    crawler_timeout: int = Field(
        default=10,
        description="请求超时时间（秒）",
        ge=1,
        le=60,
    )

    crawler_max_retries: int = Field(
        default=3,
        description="最大重试次数",
        ge=0,
        le=10,
    )


class Settings:
    """全局配置单例"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        # 初始化各配置模块
        self.app = AppConfig()
        self.database = DatabaseConfig()
        self.llm = LLMConfig()
        self.api = APIConfig()
        self.crawler = CrawlerConfig()

        self._initialized = True

    def reload(self) -> None:
        """重新加载配置"""
        self._initialized = False
        self.__init__()


# 全局配置实例
settings = Settings()


__all__ = [
    "AppConfig",
    "DatabaseConfig",
    "LLMConfig",
    "APIConfig",
    "CrawlerConfig",
    "Settings",
    "settings",
]
