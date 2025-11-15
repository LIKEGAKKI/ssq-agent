#!/bin/bash
###############################################################################
# 测试历史数据更新 API 接口
#
# 用法:
#   ./scripts/test-update-api.sh              # 测试增量更新
#   ./scripts/test-update-api.sh full         # 测试全量更新
#
# 前置条件:
#   - API 服务必须正在运行（端口 8000）
###############################################################################

set -e

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 默认参数
MODE="${1:-incremental}"
HOST="127.0.0.1"
PORT="8000"
API_URL="http://$HOST:$PORT/api/v1/history/update"

# 显示测试信息
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}测试历史数据更新 API 接口${NC}"
echo -e "${BLUE}========================================${NC}"
echo -e "API 地址: ${GREEN}$API_URL${NC}"
echo -e "更新模式: ${GREEN}$MODE${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查 API 服务是否运行
echo -e "${YELLOW}正在检查 API 服务状态...${NC}"
if ! curl -s -f "http://$HOST:$PORT/docs" > /dev/null; then
    echo -e "${RED}错误：API 服务未运行${NC}"
    echo -e "请先运行: ${GREEN}./scripts/start-api.sh --dev${NC}"
    exit 1
fi
echo -e "${GREEN}API 服务正在运行${NC}"
echo ""

# 发送更新请求
echo -e "${YELLOW}正在发送更新请求...${NC}"
echo -e "请求: POST $API_URL?mode=$MODE"
echo ""

# 使用临时文件存储响应
TEMP_FILE=$(mktemp)
HTTP_CODE=$(curl -s -w "%{http_code}" -X POST "$API_URL?mode=$MODE" -o "$TEMP_FILE")
BODY=$(cat "$TEMP_FILE")
rm -f "$TEMP_FILE"

echo -e "${BLUE}响应状态码:${NC} $HTTP_CODE"
echo -e "${BLUE}响应内容:${NC}"
echo "$BODY" | python3 -m json.tool

echo ""

# 判断结果
if [ "$HTTP_CODE" -eq 200 ]; then
    echo -e "${GREEN}✓ 测试通过：接口调用成功${NC}"

    # 提取统计信息
    NEW_COUNT=$(echo "$BODY" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('data', {}).get('new_count', 0))")
    TOTAL_COUNT=$(echo "$BODY" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('data', {}).get('total_count', 0))")
    LATEST_PERIOD=$(echo "$BODY" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('data', {}).get('latest_period', 'N/A'))")
    DURATION=$(echo "$BODY" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('data', {}).get('duration', 0))")

    echo ""
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}更新统计${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo -e "新增记录: ${GREEN}$NEW_COUNT${NC}"
    echo -e "总记录数: ${GREEN}$TOTAL_COUNT${NC}"
    echo -e "最新期号: ${GREEN}$LATEST_PERIOD${NC}"
    echo -e "耗时: ${GREEN}${DURATION}秒${NC}"
    echo -e "${BLUE}========================================${NC}"

    exit 0
else
    echo -e "${RED}✗ 测试失败：接口返回错误${NC}"
    exit 1
fi
