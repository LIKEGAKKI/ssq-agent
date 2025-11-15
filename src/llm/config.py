"""
LLM 配置管理模块

提供基于 Pydantic Settings 的配置管理，支持从环境变量读取配置。
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMConfig(BaseSettings):
    """
    LLM 配置类

    从环境变量读取配置，支持通过 .env 文件加载。
    所有配置项均带有 LLM_ 前缀。

    示例环境变量：
        LLM_API_KEY=your-api-key-here
        LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
        LLM_MODEL=glm-4-flash
        LLM_TEMPERATURE=0.7
        LLM_MAX_TOKENS=2000
        LLM_TIMEOUT=30
        LLM_MAX_RETRIES=3
    """

    model_config = SettingsConfigDict(
        env_prefix="LLM_",
        case_sensitive=False,
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    api_key: str = Field(
        ...,
        description="API 密钥",
    )

    base_url: str = Field(
        default="https://open.bigmodel.cn/api/paas/v4/",
        description="API 基础 URL",
    )

    model: str = Field(
        default="glm-4-flash",
        description="模型名称",
    )

    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="温度参数（0.0-2.0，越高越随机）",
    )

    max_tokens: int = Field(
        default=2000,
        gt=0,
        description="最大 token 数",
    )

    timeout: int = Field(
        default=30,
        gt=0,
        description="请求超时时间（秒）",
    )

    max_retries: int = Field(
        default=3,
        ge=0,
        description="最大重试次数",
    )

    def __repr__(self) -> str:
        """字符串表示（隐藏 API Key）"""
        return (
            f"LLMConfig(base_url={self.base_url!r}, "
            f"model={self.model!r}, "
            f"temperature={self.temperature}, "
            f"max_tokens={self.max_tokens}, "
            f"timeout={self.timeout}s)"
        )


__all__ = ["LLMConfig"]
