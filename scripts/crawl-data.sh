#!/bin/bash

# ======================================
# 数据爬取脚本
# ======================================
# 功能：爬取双色球历史开奖数据并存储到数据库
# 使用：
#   ./scripts/crawl-data.sh              # 增量更新
#   ./scripts/crawl-data.sh --full       # 全量爬取
#   ./scripts/crawl-data.sh --limit 100  # 获取最新100期
# ======================================

set -e  # 遇到错误立即退出

# 脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# 项目根目录
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# 切换到项目根目录
cd "${PROJECT_ROOT}"

# 激活虚拟环境
if [ ! -d ".venv" ]; then
    echo "错误: 虚拟环境不存在，请先运行 ./scripts/dev.sh"
    exit 1
fi

source .venv/bin/activate

echo "========================================"
echo "双色球预测系统 - 数据爬取"
echo "========================================"
echo ""

# 解析参数
MODE="update"
LIMIT=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --full)
            MODE="full"
            shift
            ;;
        --update)
            MODE="update"
            shift
            ;;
        --limit)
            MODE="latest"
            LIMIT="--limit $2"
            shift 2
            ;;
        -h|--help)
            echo "用法: ./scripts/crawl-data.sh [选项]"
            echo ""
            echo "选项:"
            echo "  --full          全量爬取所有历史数据"
            echo "  --update        增量更新（默认）"
            echo "  --limit N       获取最新 N 期数据"
            echo "  -h, --help      显示此帮助信息"
            echo ""
            echo "示例:"
            echo "  ./scripts/crawl-data.sh                 # 增量更新"
            echo "  ./scripts/crawl-data.sh --full          # 全量爬取"
            echo "  ./scripts/crawl-data.sh --limit 100     # 获取最新100期"
            echo ""
            exit 0
            ;;
        *)
            echo "错误: 未知选项 $1"
            echo "使用 --help 查看帮助信息"
            exit 1
            ;;
    esac
done

# 显示爬取模式
case $MODE in
    full)
        echo "爬取模式: 全量爬取"
        echo "说明: 将爬取所有历史开奖数据（可能需要较长时间）"
        ;;
    update)
        echo "爬取模式: 增量更新"
        echo "说明: 只爬取数据库中不存在的新数据"
        ;;
    latest)
        echo "爬取模式: 获取最新数据"
        echo "说明: 获取最新 N 期数据"
        ;;
esac

echo ""
echo "开始执行..."
echo "----------------------------------------"

# 执行爬取（使用 uv run）
uv run python -m src.data.cli --mode "$MODE" $LIMIT

echo "----------------------------------------"
echo "爬取完成！"
echo ""
echo "提示: 日志文件保存在 logs/ 目录下"
echo "========================================"
