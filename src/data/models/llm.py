"""
LLM 交互数据模型

包含大模型交互相关的模型：
- MessageRole: 消息角色枚举
- ChatMessage: 聊天消息
- TokenUsage: Token 使用统计
- LLMResponse: LLM 响应
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    """消息角色"""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(BaseModel):
    """聊天消息"""

    role: MessageRole = Field(
        ...,
        description="消息角色",
    )

    content: str = Field(
        ...,
        description="消息内容",
        min_length=1,
    )


class TokenUsage(BaseModel):
    """Token 使用统计"""

    prompt_tokens: int = Field(..., description="输入Token数", ge=0)
    completion_tokens: int = Field(..., description="输出Token数", ge=0)
    total_tokens: int = Field(..., description="总Token数", ge=0)

    @property
    def cost_estimate(self) -> float:
        """
        估算成本（以GLM-4-Flash为例：输入0.1元/百万，输出0.1元/百万）

        不同模型的成本不同，这里仅作参考
        """
        input_cost = self.prompt_tokens * 0.1 / 1_000_000
        output_cost = self.completion_tokens * 0.1 / 1_000_000
        return input_cost + output_cost


class LLMResponse(BaseModel):
    """LLM API 响应"""

    content: str = Field(
        ...,
        description="响应内容",
    )

    model: str = Field(
        ...,
        description="使用的模型名称",
    )

    usage: TokenUsage = Field(
        ...,
        description="Token使用统计",
    )

    finish_reason: str = Field(
        default="stop",
        description="结束原因（stop/length/content_filter等）",
    )


__all__ = [
    "MessageRole",
    "ChatMessage",
    "TokenUsage",
    "LLMResponse",
]
