# Docker 部署快速开始

本项目支持使用 Docker 一键部署前后端一体化应用。

## 快速部署

### 1. 准备环境变量

确保项目根目录下有 `.env` 文件，包含以下配置：

```bash
# 复制示例配置（如果没有 .env 文件）
cat > .env << 'EOF'
# LLM API 配置（必填）
LLM_API_KEY=your-api-key-here
LLM_BASE_URL=https://one.glbai.com/v1
LLM_MODEL=gpt-5.1-thinking

# LLM 高级配置（可选）
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000
LLM_TIMEOUT=30
LLM_MAX_RETRIES=3
EOF
```

**重要**: 请将 `your-api-key-here` 替换为您的实际 API Key。

### 2. 启动服务

使用 Docker Compose（推荐）：

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f
```

或使用 Docker 命令：

```bash
# 构建镜像
docker build -t ssq-agent:latest .

# 运行容器
docker run -d \
  --name ssq-agent \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  --restart unless-stopped \
  ssq-agent:latest
```

### 3. 访问应用

服务启动后，访问以下地址：

- **前端页面**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

## 项目架构

### 多阶段构建

Dockerfile 采用多阶段构建策略：

```
第一阶段 (frontend-builder)
├── 基于 node:20-alpine
├── 安装 pnpm
├── 构建 Vue 前端
└── 输出 dist 目录

第二阶段 (backend)
├── 基于 python:3.12-slim
├── 安装 uv 和 Python 依赖
├── 复制后端源码
├── 从第一阶段复制前端构建文件到 static/
└── 启动 FastAPI 服务
```

### 目录结构

```
/app/
├── src/                 # 后端源代码
│   ├── api/            # API 路由
│   ├── core/           # 核心业务逻辑
│   ├── data/           # 数据访问层
│   ├── llm/            # LLM 客户端
│   └── app.py          # FastAPI 应用入口
├── static/             # 前端构建文件（来自 dist/）
│   ├── index.html
│   ├── assets/
│   └── ...
├── data/               # SQLite 数据库（持久化卷）
└── logs/               # 应用日志（持久化卷）
```

## 常用命令

### 查看状态

```bash
# 查看容器状态
docker ps | grep ssq-agent

# 查看健康状态
docker inspect --format='{{.State.Health.Status}}' ssq-agent

# 查看资源使用
docker stats ssq-agent
```

### 日志管理

```bash
# 查看实时日志
docker logs -f ssq-agent

# 查看最近 100 行日志
docker logs --tail 100 ssq-agent

# 查看特定时间的日志
docker logs --since 30m ssq-agent
```

### 进入容器

```bash
# 进入容器 shell
docker exec -it ssq-agent /bin/bash

# 查看数据库
docker exec -it ssq-agent ls -lh /app/data/

# 查看日志文件
docker exec -it ssq-agent ls -lh /app/logs/
```

### 更新部署

```bash
# 停止并删除旧容器
docker-compose down

# 重新构建并启动
docker-compose up -d --build

# 清理未使用的镜像
docker image prune -f
```

### 数据管理

```bash
# 备份数据库
docker cp ssq-agent:/app/data/ssq.db ./backup_$(date +%Y%m%d_%H%M%S).db

# 恢复数据库
docker cp ./backup.db ssq-agent:/app/data/ssq.db

# 查看数据库大小
docker exec ssq-agent du -sh /app/data/
```

## 环境变量说明

| 变量名 | 说明 | 默认值 | 是否必填 |
|--------|------|--------|----------|
| `LLM_API_KEY` | LLM API 密钥 | - | ✅ 必填 |
| `LLM_BASE_URL` | LLM API 地址 | `https://open.bigmodel.cn/api/paas/v4/` | 可选 |
| `LLM_MODEL` | 模型名称 | `glm-4-flash` | 可选 |
| `LLM_TEMPERATURE` | 温度参数 | `0.7` | 可选 |
| `LLM_MAX_TOKENS` | 最大 Token | `2000` | 可选 |
| `LLM_TIMEOUT` | 超时时间（秒） | `30` | 可选 |
| `LLM_MAX_RETRIES` | 最大重试次数 | `3` | 可选 |

## 支持的 LLM 提供商

通过修改 `.env` 文件，可以切换不同的 LLM 提供商：

### 智谱 AI (GLM)
```bash
LLM_API_KEY=your-zhipu-api-key
LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
LLM_MODEL=glm-4-flash
```

### 通义千问 (Qwen)
```bash
LLM_API_KEY=your-qwen-api-key
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen-plus
```

### DeepSeek
```bash
LLM_API_KEY=your-deepseek-api-key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

### Moonshot (Kimi)
```bash
LLM_API_KEY=your-moonshot-api-key
LLM_BASE_URL=https://api.moonshot.cn/v1
LLM_MODEL=moonshot-v1-8k
```

## 故障排查

### 容器无法启动

1. 检查日志：
```bash
docker logs ssq-agent
```

2. 检查环境变量：
```bash
docker exec ssq-agent env | grep LLM
```

3. 检查端口占用：
```bash
lsof -i :8000
```

### 前端页面 404

1. 检查静态文件是否存在：
```bash
docker exec ssq-agent ls -la /app/static/
```

2. 重新构建镜像：
```bash
docker-compose up -d --build --force-recreate
```

### API 调用失败

1. 检查健康检查：
```bash
curl http://localhost:8000/health
```

2. 检查 API 文档：
```bash
curl http://localhost:8000/docs
```

3. 查看详细日志：
```bash
docker logs -f ssq-agent
```

### 数据库错误

1. 进入容器检查数据库：
```bash
docker exec -it ssq-agent /bin/bash
cd /app/data
ls -lh
```

2. 重新初始化数据库：
```bash
docker exec ssq-agent rm -f /app/data/ssq.db
docker restart ssq-agent
```

## 性能优化

### 1. 限制资源使用

修改 `docker-compose.yml`：

```yaml
services:
  ssq-agent:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

### 2. 启用日志轮转

```yaml
services:
  ssq-agent:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### 3. 使用构建缓存

```bash
# 启用 BuildKit
export DOCKER_BUILDKIT=1
docker-compose build
```

## 安全建议

1. **不要提交 `.env` 文件到 Git**
   - 已在 `.gitignore` 中排除

2. **定期更新基础镜像**
   ```bash
   docker pull python:3.12-slim
   docker pull node:20-alpine
   ```

3. **使用容器扫描工具**
   ```bash
   docker scan ssq-agent:latest
   ```

4. **限制容器权限**
   ```yaml
   services:
     ssq-agent:
       security_opt:
         - no-new-privileges:true
       read_only: true
       tmpfs:
         - /tmp
   ```

## 生产环境建议

1. **使用 HTTPS**
   - 配置 Nginx 反向代理
   - 启用 SSL/TLS

2. **配置监控**
   - Prometheus + Grafana
   - 容器健康检查告警

3. **定期备份**
   - 自动备份数据库
   - 备份日志文件

4. **日志聚合**
   - ELK Stack
   - Loki + Grafana

## 更多信息

- 完整部署文档: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- API 文档: http://localhost:8000/docs
- 项目主页: [README.md](README.md)
