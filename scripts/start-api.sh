#!/bin/bash
###############################################################################
# API 服务启动脚本
#
# 用法:
#   ./scripts/start-api.sh                    # 生产模式（默认）
#   ./scripts/start-api.sh --dev              # 开发模式（自动重载）
#   ./scripts/start-api.sh --host 0.0.0.0     # 指定主机地址
#   ./scripts/start-api.sh --port 9000        # 指定端口
#
# 参数:
#   --dev        开发模式（启用自动重载）
#   --host       主机地址（默认: 127.0.0.1）
#   --port       端口号（默认: 8000）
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
DEV_MODE=false
HOST="127.0.0.1"
PORT="8000"

# 参数解析
while [[ $# -gt 0 ]]; do
    case $1 in
        --dev)
            DEV_MODE=true
            shift
            ;;
        --host)
            HOST="$2"
            shift 2
            ;;
        --port)
            PORT="$2"
            shift 2
            ;;
        *)
            echo -e "${RED}错误：未知参数 $1${NC}"
            exit 1
            ;;
    esac
done

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo -e "${RED}错误：未找到虚拟环境 .venv${NC}"
    echo "请先运行: uv sync"
    exit 1
fi

# 检查数据库
if [ ! -f "data/ssq.db" ]; then
    echo -e "${YELLOW}警告：数据库不存在${NC}"
    echo "正在初始化数据库..."

    # 激活虚拟环境并初始化数据库
    source .venv/bin/activate
    python -c "from src.data.database import init_database; init_database()"

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}数据库初始化成功${NC}"
    else
        echo -e "${RED}数据库初始化失败${NC}"
        exit 1
    fi
fi

# 检查 API Key
if [ -z "$LLM_API_KEY" ]; then
    echo -e "${YELLOW}警告：未设置 LLM_API_KEY 环境变量${NC}"
    echo "部分功能可能无法正常工作"
    echo "建议设置环境变量: export LLM_API_KEY=your-api-key"
    echo ""
fi

# 显示配置信息
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}双色球预测系统 API 服务${NC}"
echo -e "${BLUE}========================================${NC}"
echo -e "模式: ${GREEN}$([ "$DEV_MODE" = true ] && echo "开发模式（自动重载）" || echo "生产模式")${NC}"
echo -e "地址: ${GREEN}http://$HOST:$PORT${NC}"
echo -e "文档: ${GREEN}http://$HOST:$PORT/docs${NC}"
echo -e "ReDoc: ${GREEN}http://$HOST:$PORT/redoc${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 激活虚拟环境
source .venv/bin/activate

# 构建 uvicorn 命令
UVICORN_CMD="uvicorn src.app:app --host $HOST --port $PORT"

# 如果是开发模式，添加 reload 参数
if [ "$DEV_MODE" = true ]; then
    UVICORN_CMD="$UVICORN_CMD --reload"
fi

# 启动服务
echo -e "${GREEN}正在启动 API 服务...${NC}"
echo -e "${BLUE}按 Ctrl+C 停止服务${NC}"
echo ""

$UVICORN_CMD

exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo -e "${GREEN}API 服务已停止${NC}"
else
    echo -e "${RED}API 服务异常退出，退出码: $exit_code${NC}"
    exit $exit_code
fi
