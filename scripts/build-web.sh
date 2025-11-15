#!/bin/bash

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WEB_DIR="$PROJECT_ROOT/src/web"

cd "$WEB_DIR"

echo "========================================"
echo "  构建 Vue 3 前端生产版本"
echo "========================================"

echo ""
echo "[1/2] 安装依赖..."
pnpm install

echo ""
echo "[2/2] 构建项目..."
pnpm build

echo ""
echo "========================================"
echo "  构建完成! 输出目录: $WEB_DIR/dist"
echo "========================================"
