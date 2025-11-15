# Docker 部署指南

本文档说明如何使用 Docker 部署双色球预测系统（前后端一体化）。

## 系统架构

- **前端**: Vue 3 + TypeScript + Ant Design Vue
- **后端**: Python FastAPI + SQLite
- **部署方式**: 多阶段 Docker 构建，前端构建产物集成到后端静态文件服务

## 前置要求

- Docker 20.10+
- Docker Compose 2.0+ (可选)
- 2GB+ 可用内存
- 5GB+ 可用磁盘空间

## 快速开始

### 方式一：使用 Docker Compose（推荐）

1. **配置环境变量**

创建 `.env` 文件（如果还没有）：

```bash
# LLM API 配置（必填）
LLM_API_KEY=your-api-key-here
LLM_BASE_URL=https://one.glbai.com/v1
LLM_MODEL=gpt-5.1-thinking

# LLM 高级配置（可选）
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000
LLM_TIMEOUT=30
LLM_MAX_RETRIES=3
```

2. **构建并启动服务**

```bash
# 构建镜像并启动容器
docker-compose up -d

# 查看日志
docker-compose logs -f

# 查看服务状态
docker-compose ps
```

3. **访问服务**

- **前端页面**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

4. **停止服务**

```bash
# 停止并删除容器
docker-compose down

# 停止并删除容器、卷（清除所有数据）
docker-compose down -v
```

### 方式二：使用 Docker 命令

1. **构建镜像**

```bash
docker build -t ssq-agent:latest .
```

2. **运行容器**

```bash
docker run -d \
  --name ssq-agent \
  -p 8000:8000 \
  -e LLM_API_KEY=your-api-key-here \
  -e LLM_BASE_URL=https://one.glbai.com/v1 \
  -e LLM_MODEL=gpt-5.1-thinking \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  --restart unless-stopped \
  ssq-agent:latest
```

3. **查看日志**

```bash
docker logs -f ssq-agent
```

4. **停止容器**

```bash
docker stop ssq-agent
docker rm ssq-agent
```

## 环境变量说明

### 必填环境变量

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `LLM_API_KEY` | LLM API 密钥 | `sk-xxx...` |

### 可选环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `LLM_BASE_URL` | LLM API 基础 URL | `https://open.bigmodel.cn/api/paas/v4/` |
| `LLM_MODEL` | 使用的模型名称 | `glm-4-flash` |
| `LLM_TEMPERATURE` | 模型温度参数 (0.0-2.0) | `0.7` |
| `LLM_MAX_TOKENS` | 最大生成 token 数 | `2000` |
| `LLM_TIMEOUT` | API 请求超时时间（秒） | `30` |
| `LLM_MAX_RETRIES` | API 请求最大重试次数 | `3` |

## 数据持久化

以下目录建议挂载为卷以持久化数据：

- `/app/data` - SQLite 数据库文件
- `/app/logs` - 应用日志文件

使用 Docker Compose 时，这些目录会自动映射到项目根目录。

## 健康检查

容器内置健康检查，每 30 秒检查一次 `/health` 端点：

```bash
# 查看容器健康状态
docker inspect --format='{{.State.Health.Status}}' ssq-agent
```

健康状态：
- `starting` - 启动中
- `healthy` - 健康
- `unhealthy` - 不健康

## 故障排查

### 1. 容器无法启动

```bash
# 查看详细日志
docker logs ssq-agent

# 检查配置
docker inspect ssq-agent
```

常见问题：
- LLM_API_KEY 未配置
- 端口 8000 被占用
- 内存不足

### 2. 前端页面无法访问

检查事项：
- 容器是否正常运行：`docker ps`
- 端口映射是否正确：`docker port ssq-agent`
- 防火墙是否开放 8000 端口

### 3. API 调用失败

```bash
# 查看实时日志
docker logs -f ssq-agent

# 进入容器排查
docker exec -it ssq-agent /bin/bash
```

检查事项：
- LLM API 配置是否正确
- 网络连接是否正常
- API 密钥是否有效

### 4. 数据库问题

```bash
# 进入容器
docker exec -it ssq-agent /bin/bash

# 检查数据库
ls -lh /app/data/
```

如需重置数据库：
```bash
# 停止容器
docker-compose down

# 删除数据库文件
rm -rf data/ssq.db

# 重新启动
docker-compose up -d
```

## 性能优化

### 1. 构建优化

使用构建缓存加速：

```bash
# 使用 BuildKit
DOCKER_BUILDKIT=1 docker build -t ssq-agent:latest .
```

### 2. 资源限制

限制容器资源使用：

```yaml
services:
  ssq-agent:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

### 3. 日志管理

限制日志文件大小：

```yaml
services:
  ssq-agent:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

## 生产环境部署建议

1. **使用反向代理**（如 Nginx）
   - 配置 HTTPS
   - 启用 gzip 压缩
   - 设置适当的缓存策略

2. **配置备份策略**
   - 定期备份数据库文件
   - 备份日志文件

3. **监控和告警**
   - 集成 Prometheus + Grafana
   - 配置健康检查告警

4. **安全加固**
   - 使用非 root 用户运行容器
   - 限制容器权限
   - 定期更新基础镜像

## 更新部署

### 更新到最新版本

```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker-compose up -d --build

# 或使用 Docker 命令
docker build -t ssq-agent:latest .
docker stop ssq-agent
docker rm ssq-agent
# 然后使用新镜像运行容器
```

### 回滚版本

```bash
# 如果保留了旧镜像
docker images ssq-agent

# 使用特定版本标签运行
docker run -d ... ssq-agent:v1.0.0
```

## 开发环境 vs 生产环境

| 特性 | 开发环境 | 生产环境（Docker） |
|------|----------|-------------------|
| 前端 | Vite 开发服务器 (端口 3000) | 静态文件服务 |
| 后端 | Uvicorn 开发模式 (--reload) | Uvicorn 生产模式 |
| 数据库 | 本地 SQLite | 持久化卷挂载 |
| 日志 | 控制台输出 | 文件 + 控制台 |
| 环境变量 | .env 文件 | Docker 环境变量 |

## 技术支持

如遇到问题，请提供以下信息：

1. Docker 版本：`docker --version`
2. 系统信息：`uname -a`
3. 容器日志：`docker logs ssq-agent`
4. 环境配置（脱敏后）
