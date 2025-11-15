#!/bin/bash

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WEB_DIR="$PROJECT_ROOT/src/web"

cd "$WEB_DIR"

echo "========================================"
echo "  启动 Vue 3 前端开发服务器"
echo "========================================"

if [ ! -d "node_modules" ]; then
  echo ""
  echo "[1/2] 安装依赖..."
  pnpm install
fi

echo ""
echo "[2/2] 启动开发服务器..."
pnpm dev

echo ""
echo "========================================"
echo "  前端服务启动成功!"
echo "  访问地址: http://localhost:3000"
echo "========================================"
