"""
LLM 预设配置模块

提供常用大模型供应商的预设配置，方便快速切换和使用。
"""

from dataclasses import dataclass


@dataclass
class ProviderPreset:
    """
    供应商预设配置

    包含供应商的基础信息和默认配置。
    """

    name: str
    """供应商名称"""

    base_url: str
    """API 基础 URL"""

    default_model: str
    """默认模型"""

    description: str
    """供应商和模型描述"""


# 预设配置字典
PROVIDERS: dict[str, ProviderPreset] = {
    "zhipu": ProviderPreset(
        name="智谱 AI",
        base_url="https://open.bigmodel.cn/api/paas/v4/",
        default_model="glm-4-flash",
        description="智谱 GLM-4 Flash，响应快，性价比高",
    ),
    "zhipu_plus": ProviderPreset(
        name="智谱 AI Plus",
        base_url="https://open.bigmodel.cn/api/paas/v4/",
        default_model="glm-4-plus",
        description="智谱 GLM-4 Plus，能力更强，理解更深",
    ),
    "zhipu_air": ProviderPreset(
        name="智谱 AI Air",
        base_url="https://open.bigmodel.cn/api/paas/v4/",
        default_model="glm-4-air",
        description="智谱 GLM-4 Air，免费模型，适合测试",
    ),
    "qwen": ProviderPreset(
        name="通义千问",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1/",
        default_model="qwen-turbo",
        description="阿里云通义千问 Turbo，企业级稳定性",
    ),
    "qwen_plus": ProviderPreset(
        name="通义千问 Plus",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1/",
        default_model="qwen-plus",
        description="通义千问 Plus，能力更强，适合复杂任务",
    ),
    "qwen_max": ProviderPreset(
        name="通义千问 Max",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1/",
        default_model="qwen-max",
        description="通义千问 Max，旗舰模型，性能最强",
    ),
    "deepseek": ProviderPreset(
        name="DeepSeek",
        base_url="https://api.deepseek.com/",
        default_model="deepseek-chat",
        description="DeepSeek Chat，性价比极高，适合大规模调用",
    ),
    "deepseek_coder": ProviderPreset(
        name="DeepSeek Coder",
        base_url="https://api.deepseek.com/",
        default_model="deepseek-coder",
        description="DeepSeek Coder，代码生成专用模型",
    ),
    "moonshot": ProviderPreset(
        name="月之暗面",
        base_url="https://api.moonshot.cn/v1/",
        default_model="moonshot-v1-8k",
        description="Moonshot 8K，支持长上下文",
    ),
    "moonshot_32k": ProviderPreset(
        name="月之暗面 32K",
        base_url="https://api.moonshot.cn/v1/",
        default_model="moonshot-v1-32k",
        description="Moonshot 32K，支持超长上下文",
    ),
    "moonshot_128k": ProviderPreset(
        name="月之暗面 128K",
        base_url="https://api.moonshot.cn/v1/",
        default_model="moonshot-v1-128k",
        description="Moonshot 128K，支持极长上下文",
    ),
}


def get_provider(provider_key: str) -> ProviderPreset:
    """
    根据 key 获取供应商预设配置

    Args:
        provider_key: 供应商 key（如 'zhipu', 'qwen', 'deepseek'）

    Returns:
        ProviderPreset: 供应商预设配置

    Raises:
        ValueError: 供应商不存在

    示例：
        >>> preset = get_provider("zhipu")
        >>> print(preset.name)
        智谱 AI
        >>> print(preset.base_url)
        https://open.bigmodel.cn/api/paas/v4/
    """
    if provider_key not in PROVIDERS:
        available = ", ".join(PROVIDERS.keys())
        raise ValueError(
            f"未知的供应商: {provider_key!r}，"
            f"可用的供应商有: {available}"
        )
    return PROVIDERS[provider_key]


def list_providers() -> dict[str, ProviderPreset]:
    """
    列出所有可用的供应商

    Returns:
        dict[str, ProviderPreset]: 供应商字典（key -> ProviderPreset）

    示例：
        >>> providers = list_providers()
        >>> for key, preset in providers.items():
        ...     print(f"{key}: {preset.name} - {preset.default_model}")
        zhipu: 智谱 AI - glm-4-flash
        qwen: 通义千问 - qwen-turbo
        ...
    """
    return PROVIDERS.copy()


__all__ = [
    "ProviderPreset",
    "PROVIDERS",
    "get_provider",
    "list_providers",
]
