#!/bin/bash

# ======================================
# 开发环境启动脚本
# ======================================
# 功能：启动开发环境（热重载模式）
# 使用：./scripts/dev.sh
# ======================================

set -e  # 遇到错误立即退出

# 脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# 项目根目录
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "========================================"
echo "双色球预测系统 - 开发环境启动"
echo "========================================"
echo "项目目录: ${PROJECT_ROOT}"
echo ""

# 切换到项目根目录
cd "${PROJECT_ROOT}"

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo "创建虚拟环境..."
    uv venv
fi

# 同步依赖
echo "同步项目依赖..."
uv sync

# 检查环境变量文件
if [ ! -f ".env" ]; then
    echo "警告: 未找到 .env 文件"
    echo "将复制 .env.example 为 .env"
    cp .env.example .env
    echo "✓ 已创建 .env 文件，请填写必要的配置"
    echo ""
fi

# 初始化数据库（如果需要）
if [ ! -f "data/drawings/ssq.db" ]; then
    echo "数据库不存在，正在初始化..."
    bash scripts/init_db.sh
fi

# 设置开发环境变量
export DEBUG=true
export API_RELOAD=true
export LOG_LEVEL=DEBUG

echo ""
echo "========================================"
echo "开发环境配置:"
echo "  - DEBUG: true"
echo "  - API_RELOAD: true"
echo "  - LOG_LEVEL: DEBUG"
echo "========================================"
echo ""

# 启动 API 服务（开发模式）
bash scripts/start-api.sh
