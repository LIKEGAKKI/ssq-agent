"""
预测结果验证器

负责验证和解析 LLM 返回的预测结果，确保：
1. JSON 格式正确
2. 数据结构符合要求
3. 号码合法性（范围、数量、唯一性）
"""

import json
import re
from typing import Any


class PredictionValidator:
    """预测结果验证器"""

    def __init__(self) -> None:
        """初始化验证器"""
        pass

    def validate_and_parse(self, llm_response: str) -> dict[str, Any]:
        """
        验证并解析 LLM 响应

        Args:
            llm_response: LLM 返回的原始文本

        Returns:
            dict: 解析后的预测数据，格式：
                {
                    "predictions": [
                        {
                            "red_balls": [1, 5, 12, 23, 28, 33],
                            "blue_ball": 8,
                            "reasoning": "..."
                        }
                    ],
                    "count": 1
                }

        Raises:
            ValueError: 验证失败
        """
        # 1. 提取 JSON
        json_data = self._extract_json(llm_response)

        # 2. 验证 JSON 结构
        self._validate_json_structure(json_data)

        # 3. 验证每组号码
        predictions = json_data.get("predictions", [])
        validated_predictions = []

        for i, pred in enumerate(predictions):
            try:
                validated = self._validate_single_prediction(pred)
                validated_predictions.append(validated)
            except ValueError as e:
                raise ValueError(f"第 {i+1} 组预测验证失败: {e}")

        return {"predictions": validated_predictions, "count": len(validated_predictions)}

    def _extract_json(self, text: str) -> dict:
        """
        从文本中提取 JSON

        Args:
            text: LLM 返回的原始文本

        Returns:
            dict: 解析后的 JSON 对象

        Raises:
            ValueError: 无法提取有效的 JSON
        """
        # 尝试直接解析
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 尝试提取 JSON 代码块（```json ... ```）
        json_pattern = r"```json\s*(.*?)\s*```"
        matches = re.findall(json_pattern, text, re.DOTALL)
        if matches:
            try:
                return json.loads(matches[0])
            except json.JSONDecodeError:
                pass

        # 尝试查找 JSON 对象（{ ... }）
        json_pattern2 = r"\{[\s\S]*\}"
        matches = re.findall(json_pattern2, text)
        if matches:
            for match in matches:
                try:
                    return json.loads(match)
                except json.JSONDecodeError:
                    continue

        raise ValueError("无法从响应中提取有效的 JSON 格式")

    def _validate_json_structure(self, data: dict) -> None:
        """
        验证 JSON 结构

        Args:
            data: 解析后的 JSON 数据

        Raises:
            ValueError: 结构不符合要求
        """
        if not isinstance(data, dict):
            raise ValueError("JSON 必须是对象类型")

        if "predictions" not in data:
            raise ValueError("JSON 必须包含 'predictions' 字段")

        predictions = data["predictions"]
        if not isinstance(predictions, list) or len(predictions) == 0:
            raise ValueError("'predictions' 必须是非空数组")

    def _validate_single_prediction(self, pred: dict) -> dict:
        """
        验证单组预测

        Args:
            pred: 单组预测数据

        Returns:
            dict: 验证后的预测数据（红球升序排列）

        Raises:
            ValueError: 验证失败
        """
        # 验证必需字段
        if "red_balls" not in pred:
            raise ValueError("缺少 'red_balls' 字段")
        if "blue_ball" not in pred:
            raise ValueError("缺少 'blue_ball' 字段")

        red_balls = pred["red_balls"]
        blue_ball = pred["blue_ball"]

        # 验证红球
        if not isinstance(red_balls, list):
            raise ValueError("red_balls 必须是数组")
        if len(red_balls) != 6:
            raise ValueError(f"红球必须是 6 个，当前 {len(red_balls)} 个")

        # 验证红球范围和唯一性
        for ball in red_balls:
            if not isinstance(ball, int):
                raise ValueError(f"红球必须是整数: {ball}")
            if ball < 1 or ball > 33:
                raise ValueError(f"红球必须在 1-33 范围内: {ball}")

        if len(red_balls) != len(set(red_balls)):
            raise ValueError(f"红球不能重复: {red_balls}")

        # 验证蓝球
        if not isinstance(blue_ball, int):
            raise ValueError(f"蓝球必须是整数: {blue_ball}")
        if blue_ball < 1 or blue_ball > 16:
            raise ValueError(f"蓝球必须在 1-16 范围内: {blue_ball}")

        # 确保红球升序
        red_balls_sorted = sorted(red_balls)

        return {
            "red_balls": red_balls_sorted,
            "blue_ball": blue_ball,
            "reasoning": pred.get("reasoning", ""),
        }


__all__ = ["PredictionValidator"]
