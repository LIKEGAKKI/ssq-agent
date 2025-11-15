#!/usr/bin/env python3
"""
测试 LLM 客户端的健壮性

用于验证 LLM 客户端能否正确处理各种 API 响应格式
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.data.models.llm import ChatMessage, MessageRole
from src.llm.client import LLMClient
from src.utils.logger import get_logger

logger = get_logger("test-llm")


async def test_basic_chat():
    """测试基本的聊天功能"""
    logger.info("开始测试基本聊天功能...")

    client = LLMClient()

    try:
        messages = [
            ChatMessage(
                role=MessageRole.USER,
                content="请用一句话介绍双色球彩票。"
            )
        ]

        response = await client.chat_completion(messages=messages)

        logger.info(f"响应成功！")
        logger.info(f"模型: {response.model}")
        logger.info(f"内容长度: {len(response.content)} 字符")
        logger.info(f"Token 使用: {response.usage.total_tokens}")
        logger.info(f"完成原因: {response.finish_reason}")
        logger.info(f"内容预览: {response.content[:100]}...")

        return True

    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)
        return False
    finally:
        await client.close()


async def test_multiple_requests():
    """测试多次请求"""
    logger.info("开始测试多次请求...")

    client = LLMClient()

    try:
        questions = [
            "1+1等于几？",
            "什么是 Python？",
            "今天天气怎么样？",
        ]

        for i, question in enumerate(questions, 1):
            logger.info(f"第 {i} 次请求: {question}")

            messages = [ChatMessage(role=MessageRole.USER, content=question)]
            response = await client.chat_completion(messages=messages)

            logger.info(f"响应 {i}: {response.content[:50]}... (tokens: {response.usage.total_tokens})")

            # 短暂延迟避免速率限制
            await asyncio.sleep(1)

        logger.info(f"总计使用 Token: {client.get_total_tokens_used()}")
        return True

    except Exception as e:
        logger.error(f"测试失败: {e}", exc_info=True)
        return False
    finally:
        await client.close()


async def main():
    """运行所有测试"""
    logger.info("=" * 60)
    logger.info("LLM 客户端健壮性测试")
    logger.info("=" * 60)

    tests = [
        ("基本聊天功能", test_basic_chat),
        ("多次请求", test_multiple_requests),
    ]

    results = []

    for name, test_func in tests:
        logger.info("")
        logger.info(f"{'=' * 60}")
        logger.info(f"测试: {name}")
        logger.info(f"{'=' * 60}")

        try:
            success = await test_func()
            results.append((name, success))
        except Exception as e:
            logger.error(f"测试 '{name}' 发生异常: {e}", exc_info=True)
            results.append((name, False))

    # 打印测试结果摘要
    logger.info("")
    logger.info("=" * 60)
    logger.info("测试结果摘要")
    logger.info("=" * 60)

    for name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        logger.info(f"{status} - {name}")

    # 统计
    passed = sum(1 for _, success in results if success)
    total = len(results)
    logger.info(f"\n总计: {passed}/{total} 个测试通过")

    # 返回退出码
    return 0 if passed == total else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
