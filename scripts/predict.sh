#!/bin/bash
###############################################################################
# 双色球预测脚本
#
# 用法:
#   ./scripts/predict.sh                         # 默认参数（均衡型策略，3组预测）
#   ./scripts/predict.sh balanced 5 100          # 均衡型策略，5组预测，参考100期
#   ./scripts/predict.sh conservative 1 50       # 保守型策略，1组预测，参考50期
#   ./scripts/predict.sh aggressive 3 150        # 激进型策略，3组预测，参考150期
#
# 参数:
#   $1: 策略 (conservative/aggressive/balanced，默认: balanced)
#   $2: 预测组数 (默认: 3)
#   $3: 参考期数 (默认: 100)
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

# 参数解析
STRATEGY="${1:-balanced}"
COUNT="${2:-3}"
PERIODS="${3:-100}"

# 验证策略参数
if [[ ! "$STRATEGY" =~ ^(conservative|aggressive|balanced)$ ]]; then
    echo -e "${RED}错误：策略参数无效，必须是 conservative、aggressive 或 balanced${NC}"
    exit 1
fi

# 验证数字参数
if ! [[ "$COUNT" =~ ^[0-9]+$ ]] || [ "$COUNT" -lt 1 ] || [ "$COUNT" -gt 10 ]; then
    echo -e "${RED}错误：预测组数必须是 1-10 之间的整数${NC}"
    exit 1
fi

if ! [[ "$PERIODS" =~ ^[0-9]+$ ]] || [ "$PERIODS" -lt 30 ] || [ "$PERIODS" -gt 500 ]; then
    echo -e "${RED}错误：参考期数必须是 30-500 之间的整数${NC}"
    exit 1
fi

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo -e "${RED}错误：未找到虚拟环境 .venv${NC}"
    echo "请先运行: uv sync"
    exit 1
fi

# 检查数据库
if [ ! -f "data/ssq.db" ]; then
    echo -e "${YELLOW}警告：数据库不存在，请先运行 ./scripts/init_db.sh${NC}"
    exit 1
fi

# 检查 API Key
if [ -z "$LLM_API_KEY" ]; then
    echo -e "${YELLOW}警告：未设置 LLM_API_KEY 环境变量${NC}"
    echo "请设置环境变量: export LLM_API_KEY=your-api-key"
    exit 1
fi

# 显示配置信息
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}双色球预测系统${NC}"
echo -e "${BLUE}========================================${NC}"
echo -e "策略: ${GREEN}$STRATEGY${NC}"
echo -e "预测组数: ${GREEN}$COUNT${NC}"
echo -e "参考期数: ${GREEN}$PERIODS${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 激活虚拟环境并运行预测
source .venv/bin/activate
python -m src.core.cli_predictor \
    --strategy "$STRATEGY" \
    --count "$COUNT" \
    --periods "$PERIODS"

exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo -e "${GREEN}预测成功！${NC}"
else
    echo -e "${RED}预测失败，退出码: $exit_code${NC}"
    exit $exit_code
fi
