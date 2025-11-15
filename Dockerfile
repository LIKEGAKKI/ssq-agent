# ============================================
# 第一阶段：构建前端
# ============================================
FROM node:20-alpine AS frontend-builder

# 设置工作目录
WORKDIR /app/frontend

# 安装 pnpm
RUN corepack enable && corepack prepare pnpm@latest --activate

# 复制前端依赖文件
COPY src/web/package.json src/web/pnpm-lock.yaml ./

# 安装依赖
RUN pnpm install --frozen-lockfile

# 复制前端源代码
COPY src/web/ ./

# 构建前端
RUN pnpm build

# ============================================
# 第二阶段：构建后端运行环境
# ============================================
FROM python:3.12-slim AS backend

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# 安装系统依赖
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# 安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# 设置工作目录
WORKDIR /app

# 复制 Python 依赖文件
COPY pyproject.toml ./

# 创建虚拟环境并安装依赖
RUN uv venv .venv && \
    uv pip install -r pyproject.toml

# 复制后端源代码
COPY src/ ./src/

# 从前端构建阶段复制构建文件到 static 目录
COPY --from=frontend-builder /app/frontend/dist ./static

# 创建必要的目录
RUN mkdir -p data logs

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令
CMD [".venv/bin/uvicorn", "src.app:app", "--host", "0.0.0.0", "--port", "8000"]
