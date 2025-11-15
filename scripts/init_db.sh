#!/bin/bash

# ======================================
# 数据库初始化脚本
# ======================================
# 功能：初始化 SQLite 数据库表结构
# 使用：./scripts/init_db.sh
# ======================================

set -e  # 遇到错误立即退出

# 脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# 项目根目录
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "========================================"
echo "双色球预测系统 - 数据库初始化"
echo "========================================"
echo "项目目录: ${PROJECT_ROOT}"
echo ""

# 切换到项目根目录
cd "${PROJECT_ROOT}"

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo "错误: 未找到虚拟环境 .venv"
    echo "请先运行: uv venv"
    exit 1
fi

# 激活虚拟环境并运行初始化
echo "正在初始化数据库..."
uv run python -c "
from src.data.database import init_database
from src.utils.logger import setup_logger

# 初始化日志系统
setup_logger(level='INFO', console_output=True)

# 初始化数据库
init_database()

print('')
print('✓ 数据库初始化完成！')
"

echo ""
echo "========================================"
echo "初始化完成"
echo "========================================"
