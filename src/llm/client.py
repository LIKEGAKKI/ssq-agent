"""
LLM 客户端封装模块

基于 OpenAI SDK 提供统一的 LLM 调用接口。
支持多个国内大模型供应商（智谱、通义千问、DeepSeek、Moonshot 等）。
"""

import time
from typing import AsyncIterator

from openai import APIError, APITimeoutError, AsyncOpenAI, RateLimitError

from src.data.models.llm import ChatMessage, LLMResponse, TokenUsage
from src.utils.config import settings
from src.utils.logger import get_logger


class LLMClient:
    """
    LLM 客户端（基于 OpenAI SDK）

    通过配置不同的 base_url 和 api_key 来支持不同的大模型供应商。
    所有供应商均使用 OpenAI 兼容的 API 格式。

    示例：
        # 使用默认配置（从环境变量读取）
        client = LLMClient()

        # 调用聊天补全
        messages = [ChatMessage(role=MessageRole.USER, content="你好")]
        response = await client.chat_completion(messages)
        print(response.content)
    """

    def __init__(self) -> None:
        """
        初始化 LLM 客户端

        从全局配置中读取 LLM 配置信息
        """
        llm_config = settings.llm
        self.client = AsyncOpenAI(
            api_key=llm_config.get_api_key(),
            base_url=llm_config.get_base_url(),
            timeout=llm_config.llm_timeout,
            max_retries=llm_config.llm_max_retries,
        )
        self.logger = get_logger("llm")
        self.total_tokens_used = 0

        # 记录初始化信息
        self.logger.info(
            f"LLM 客户端已初始化: provider={llm_config.llm_provider}, "
            f"model={llm_config.llm_model}"
        )

    async def chat_completion(
        self,
        messages: list[ChatMessage],
        temperature: float | None = None,
        max_tokens: int | None = None,
        model: str | None = None,
    ) -> LLMResponse:
        """
        调用聊天补全 API

        Args:
            messages: 对话消息列表
            temperature: 温度参数（覆盖配置中的默认值）
            max_tokens: 最大 token 数（覆盖配置中的默认值）
            model: 模型名称（覆盖配置中的默认值）

        Returns:
            LLMResponse: LLM 响应结果

        Raises:
            RateLimitError: API 速率限制
            APITimeoutError: API 请求超时
            APIError: API 调用失败
        """
        # 使用配置中的默认值
        llm_config = settings.llm
        temperature = temperature if temperature is not None else llm_config.llm_temperature
        max_tokens = max_tokens or llm_config.llm_max_tokens
        model = model or llm_config.llm_model

        # 转换消息格式为 OpenAI API 格式
        api_messages = [
            {"role": msg.role.value, "content": msg.content} for msg in messages
        ]

        # 记录请求日志
        self.logger.info(
            f"调用 LLM API: model={model}, temperature={temperature}, "
            f"messages_count={len(messages)}"
        )
        self.logger.debug(f"请求消息: {api_messages}")

        # 记录开始时间
        start_time = time.time()

        try:
            # 调用 OpenAI API
            response = await self.client.chat.completions.create(
                model=model,
                messages=api_messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            # 计算耗时
            elapsed_time = time.time() - start_time

            # 详细日志记录响应类型和内容
            self.logger.debug(f"响应类型: {type(response)}")
            self.logger.debug(f"响应内容 (前 500 字符): {str(response)[:500]}")

            # 检查响应类型
            if isinstance(response, str):
                # 如果返回的是字符串，说明 API 返回了错误或非标准响应
                self.logger.error(f"API 返回了字符串而不是 ChatCompletion 对象: {response}")
                raise APIError(f"API 返回了非标准响应: {response}")

            # 验证响应对象是否包含必需的属性
            if not hasattr(response, 'choices') or not response.choices:
                self.logger.error(f"API 响应缺少 choices 属性或为空: {response}")
                raise APIError("API 响应格式错误：缺少 choices 属性")

            if not hasattr(response, 'usage'):
                self.logger.warning("API 响应缺少 usage 属性，使用默认值")
                # 使用默认值
                usage = TokenUsage(
                    prompt_tokens=0,
                    completion_tokens=0,
                    total_tokens=0,
                )
            else:
                # 提取 Token 使用统计
                usage = TokenUsage(
                    prompt_tokens=response.usage.prompt_tokens,
                    completion_tokens=response.usage.completion_tokens,
                    total_tokens=response.usage.total_tokens,
                )

            # 提取响应内容
            content = response.choices[0].message.content or ""
            finish_reason = response.choices[0].finish_reason

            # 累计 Token 使用量
            self.total_tokens_used += usage.total_tokens

            # 记录响应日志
            self.logger.info(
                f"LLM 响应成功: tokens={usage.total_tokens}, "
                f"finish_reason={finish_reason}, elapsed={elapsed_time:.2f}s"
            )
            self.logger.debug(f"响应内容 (前 200 字符): {content[:200]}...")

            # 构造响应对象
            return LLMResponse(
                content=content,
                model=model,
                finish_reason=finish_reason,
                usage=usage,
            )

        except RateLimitError as e:
            self.logger.error(f"API 速率限制: {e}", exc_info=True)
            raise
        except APITimeoutError as e:
            self.logger.error(f"API 请求超时: {e}", exc_info=True)
            raise
        except APIError as e:
            self.logger.error(f"API 调用失败: {e}", exc_info=True)
            raise
        except AttributeError as e:
            # 特别处理属性错误（如 'choices' 属性不存在）
            self.logger.error(
                f"响应对象属性错误: {e}\n"
                f"这通常意味着 API 返回了非标准格式的响应。\n"
                f"请检查 API 配置和网络连接。",
                exc_info=True
            )
            raise APIError(f"API 响应格式错误: {e}")
        except Exception as e:
            self.logger.error(
                f"未知错误: {e}\n"
                f"错误类型: {type(e).__name__}",
                exc_info=True
            )
            raise

    async def chat_completion_stream(
        self,
        messages: list[ChatMessage],
        temperature: float | None = None,
        max_tokens: int | None = None,
        model: str | None = None,
    ) -> AsyncIterator[str]:
        """
        流式聊天补全（实时返回生成的文本片段）

        Args:
            messages: 对话消息列表
            temperature: 温度参数
            max_tokens: 最大 token 数
            model: 模型名称

        Yields:
            str: 每次生成的文本片段

        Raises:
            RateLimitError: API 速率限制
            APITimeoutError: API 请求超时
            APIError: API 调用失败
        """
        # 使用配置中的默认值
        llm_config = settings.llm
        temperature = temperature if temperature is not None else llm_config.llm_temperature
        max_tokens = max_tokens or llm_config.llm_max_tokens
        model = model or llm_config.llm_model

        # 转换消息格式
        api_messages = [
            {"role": msg.role.value, "content": msg.content} for msg in messages
        ]

        # 记录请求日志
        self.logger.info(f"流式调用 LLM API: model={model}")

        try:
            # 调用流式 API
            stream = await self.client.chat.completions.create(
                model=model,
                messages=api_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )

            # 逐个返回生成的文本片段
            chunk_count = 0
            async for chunk in stream:
                # 检查 chunk 格式
                if not hasattr(chunk, 'choices') or not chunk.choices:
                    self.logger.warning(f"收到格式异常的 chunk: {chunk}")
                    continue

                if chunk.choices[0].delta.content:
                    chunk_count += 1
                    yield chunk.choices[0].delta.content

            self.logger.info(f"流式响应完成，共收到 {chunk_count} 个文本片段")

        except RateLimitError as e:
            self.logger.error(f"API 速率限制: {e}", exc_info=True)
            raise
        except APITimeoutError as e:
            self.logger.error(f"API 请求超时: {e}", exc_info=True)
            raise
        except APIError as e:
            self.logger.error(f"API 调用失败: {e}", exc_info=True)
            raise
        except AttributeError as e:
            self.logger.error(
                f"流式响应对象属性错误: {e}\n"
                f"这通常意味着 API 返回了非标准格式的响应。",
                exc_info=True
            )
            raise APIError(f"流式 API 响应格式错误: {e}")
        except Exception as e:
            self.logger.error(
                f"流式调用未知错误: {e}\n"
                f"错误类型: {type(e).__name__}",
                exc_info=True
            )
            raise

    def get_total_tokens_used(self) -> int:
        """
        获取累计使用的 Token 数量

        Returns:
            int: 累计使用的 Token 数
        """
        return self.total_tokens_used

    async def close(self) -> None:
        """关闭客户端，释放资源"""
        await self.client.close()
        self.logger.info("LLM 客户端已关闭")

    async def __aenter__(self) -> "LLMClient":
        """异步上下文管理器入口"""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """异步上下文管理器退出"""
        await self.close()


__all__ = ["LLMClient"]
