"""
LLM (Large Language Model) 集成模块

本模块提供统一的大语言模型接口，支持多个国内供应商：
- 智谱 AI (GLM-4)
- 通义千问 (Qwen)
- DeepSeek
- 月之暗面 (Moonshot)

核心组件：
- LLMConfig: 配置管理
- LLMClient: 客户端封装
- ProviderPreset: 供应商预设
"""

from src.llm.client import LLMClient
from src.llm.config import LLMConfig
from src.llm.presets import PROVIDERS, ProviderPreset, get_provider, list_providers

__all__ = [
    "LLMClient",
    "LLMConfig",
    "ProviderPreset",
    "PROVIDERS",
    "get_provider",
    "list_providers",
]
