"""
LLM 命令行测试工具

提供命令行接口用于测试 LLM 客户端功能。

用法:
    # 列出所有可用的供应商
    python -m src.llm.cli_llm --list-providers

    # 使用默认配置发送提示词
    python -m src.llm.cli_llm --prompt "你好，请介绍一下双色球"

    # 指定供应商
    python -m src.llm.cli_llm --provider zhipu --prompt "预测下一期双色球"

    # 自定义参数
    python -m src.llm.cli_llm --provider qwen --model qwen-plus \\
        --temperature 0.8 --prompt "分析历史数据"

    # 流式输出
    python -m src.llm.cli_llm --provider deepseek --stream \\
        --prompt "讲一个关于双色球的故事"
"""

import argparse
import asyncio
import sys

from src.data.models.llm import ChatMessage, MessageRole
from src.llm.client import LLMClient
from src.llm.config import LLMConfig
from src.llm.presets import get_provider, list_providers


def print_providers() -> None:
    """打印所有可用的供应商"""
    providers = list_providers()
    print("\n" + "=" * 70)
    print("可用的 LLM 供应商:")
    print("=" * 70)
    print()

    for key, preset in providers.items():
        print(f"  {key:20} | {preset.name:15} | {preset.default_model}")
        print(f"  {'':20} | {preset.description}")
        print(f"  {'':20} | {preset.base_url}")
        print()

    print("=" * 70)
    print("使用示例:")
    print("  python -m src.llm.cli_llm --provider zhipu --prompt '你好'")
    print("=" * 70)


async def chat_completion(
    prompt: str,
    provider: str | None = None,
    model: str | None = None,
    temperature: float | None = None,
    stream: bool = False,
) -> None:
    """
    执行聊天补全

    Args:
        prompt: 用户提示词
        provider: 供应商 key
        model: 模型名称
        temperature: 温度参数
        stream: 是否使用流式输出
    """
    # 构造配置
    config = LLMConfig()

    # 如果指定了供应商，使用预设配置
    if provider:
        try:
            preset = get_provider(provider)
            config.base_url = preset.base_url
            config.model = model or preset.default_model
            print(f"\n使用供应商: {preset.name}")
            print(f"模型: {config.model}")
            print(f"Base URL: {config.base_url}")
        except ValueError as e:
            print(f"\n错误: {e}")
            return

    # 覆盖温度参数
    if temperature is not None:
        config.temperature = temperature

    # 创建客户端
    async with LLMClient(config) as client:
        # 构造消息
        messages = [ChatMessage(role=MessageRole.USER, content=prompt)]

        # 打印请求信息
        print(f"\n{'=' * 70}")
        print(f"提示词: {prompt}")
        print(f"{'=' * 70}\n")

        try:
            if stream:
                # 流式输出
                print("LLM 响应 (流式):\n")
                async for chunk in client.chat_completion_stream(messages):
                    print(chunk, end="", flush=True)
                print("\n")
            else:
                # 标准输出
                print("正在请求 LLM...\n")
                response = await client.chat_completion(messages)

                print(f"LLM 响应:\n")
                print(response.content)
                print(f"\n{'=' * 70}")
                print(f"Token 使用: {response.usage.total_tokens} "
                      f"(提示={response.usage.prompt_tokens}, "
                      f"补全={response.usage.completion_tokens})")
                print(f"成本估算: ¥{response.usage.cost_estimate:.6f}")
                print(f"结束原因: {response.finish_reason}")
                print(f"{'=' * 70}")

        except Exception as e:
            print(f"\n错误: {e}")
            import traceback
            traceback.print_exc()


def main() -> None:
    """主函数"""
    parser = argparse.ArgumentParser(
        description="LLM 命令行测试工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 列出供应商
  python -m src.llm.cli_llm --list-providers

  # 测试调用
  python -m src.llm.cli_llm --prompt "你好"

  # 指定供应商
  python -m src.llm.cli_llm --provider zhipu --prompt "预测双色球"

  # 流式输出
  python -m src.llm.cli_llm --provider deepseek --stream --prompt "讲故事"
        """,
    )

    parser.add_argument(
        "--list-providers",
        action="store_true",
        help="列出所有可用的供应商",
    )

    parser.add_argument(
        "--prompt",
        type=str,
        help="用户提示词",
    )

    parser.add_argument(
        "--provider",
        type=str,
        choices=list(list_providers().keys()),
        help="供应商（zhipu/qwen/deepseek/moonshot 等）",
    )

    parser.add_argument(
        "--model",
        type=str,
        help="指定模型名称（覆盖供应商默认模型）",
    )

    parser.add_argument(
        "--temperature",
        type=float,
        help="温度参数 (0.0-2.0)",
    )

    parser.add_argument(
        "--stream",
        action="store_true",
        help="使用流式输出",
    )

    args = parser.parse_args()

    # 列出供应商
    if args.list_providers:
        print_providers()
        return

    # 检查必需参数
    if not args.prompt:
        print("错误: 请提供 --prompt 参数")
        print("\n使用 --help 查看帮助信息")
        sys.exit(1)

    # 执行聊天补全
    asyncio.run(
        chat_completion(
            prompt=args.prompt,
            provider=args.provider,
            model=args.model,
            temperature=args.temperature,
            stream=args.stream,
        )
    )


if __name__ == "__main__":
    main()
