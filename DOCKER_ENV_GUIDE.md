# Docker 环境变量启动指南

## 概述

现在 PandasAI 服务已支持通过环境变量进行完整的 Docker 容器化部署。容器启动时会自动读取环境变量并构建相应的启动参数。

主要特性：
- 🔋 **完整环境变量支持**：所有配置都可通过环境变量设置
- 🚀 **自动启动脚本**：`docker-entrypoint.sh` 自动解析环境变量
- 🌐 **多环境支持**：开发、测试、生产环境灵活切换
- 🔐 **安全配置**：API 密钥通过环境变量传递，不暴露在镜像中

## 快速开始

### 1. 准备配置文件

```bash
# 复制示例配置文件
cp env.example .env

# 编辑配置文件，设置您的API密钥
nano .env
```

### 2. 启动服务

```bash
# 基础启动
docker-compose up -d

# 或者直接使用 Docker
docker build -t pandasai:latest .
docker run -d \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:latest
```

## 环境变量配置

### 必需环境变量

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `LLM_API_KEY` | LLM API密钥 | `sk-xxx...` |

### 可选环境变量

| 变量名 | 说明 | 默认值 | 示例 |
|--------|------|--------|------|
| `LLM_API_URL` | LLM API地址 | 阿里云地址 | `https://api.openai.com/v1/chat/completions` |
| `LLM_API_MODEL` | LLM模型名称 | `qwen3-30b-a3b-instruct-2507` | `qwen-turbo` |
| `LLM_TEMPERATURE` | 模型温度参数 | `0.7` | `0.5` |
| `SERVER_HOST` | 服务器监听地址 | `0.0.0.0` | `127.0.0.1` |
| `SERVER_PORT` | 服务器端口 | `8000` | `8080` |

## 部署方式

### 1. 使用 Docker Compose (推荐)

**基础部署：**
```bash
# 设置环境变量
export LLM_API_KEY=your_api_key

# 启动服务
docker-compose up -d
```

**带 Redis 缓存：**
```bash
docker-compose --profile with-redis up -d
```

**自定义配置：**
```bash
# 使用不同端口
export SERVER_PORT=8080
docker-compose up -d
```

### 2. 直接使用 Docker

**基础启动：**
```bash
docker run -d \
  --name pandasai-service \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:latest
```

**完整配置启动：**
```bash
docker run -d \
  --name pandasai-service \
  -p 8080:8080 \
  -e LLM_API_KEY=your_api_key \
  -e LLM_API_MODEL=qwen-turbo \
  -e LLM_TEMPERATURE=0.5 \
  -e SERVER_PORT=8080 \
  -v $(pwd)/charts:/app/charts \
  -v $(pwd)/logs:/app/logs \
  pandasai:latest
```

### 3. 使用环境文件

**创建 .env 文件：**
```bash
cat > .env << EOF
LLM_API_KEY=your_actual_api_key
LLM_API_MODEL=qwen3-30b-a3b-instruct-2507
LLM_TEMPERATURE=0.7
SERVER_PORT=8000
EOF
```

**启动服务：**
```bash
docker run -d \
  --name pandasai-service \
  -p 8000:8000 \
  --env-file .env \
  pandasai:latest
```

## 构建配置

### 多阶段构建 (可选优化)

可以创建更小的生产镜像：

```dockerfile
# 多阶段构建示例
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
# ... 其他配置
```

### 构建参数

```bash
# 构建时传递参数
docker build \
  --build-arg PYTHON_VERSION=3.11 \
  -t pandasai:latest .
```

## 容器管理

### 查看日志
```bash
# 查看容器日志
docker logs pandasai-service

# 实时查看日志
docker logs -f pandasai-service

# 使用 docker-compose
docker-compose logs -f
```

### 检查容器状态
```bash
# 检查容器运行状态
docker ps

# 检查健康状态
docker inspect pandasai-service | grep Health

# 执行健康检查
curl http://localhost:8000/health
```

### 容器调试
```bash
# 进入容器
docker exec -it pandasai-service bash

# 查看环境变量
docker exec pandasai-service env | grep LLM

# 查看配置
curl http://localhost:8000/config
```

## 数据持久化

### 挂载目录
```bash
docker run -d \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/charts:/app/charts \
  pandasai:latest
```

### 使用命名卷
```bash
# 创建命名卷
docker volume create pandasai-data

# 使用命名卷
docker run -d \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  -v pandasai-data:/app/data \
  pandasai:latest
```

## 生产环境部署

### 1. 资源限制
```bash
docker run -d \
  --name pandasai-service \
  --memory=2g \
  --cpus=1.0 \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:latest
```

### 2. 重启策略
```bash
docker run -d \
  --name pandasai-service \
  --restart=unless-stopped \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:latest
```

### 3. 网络配置
```bash
# 创建自定义网络
docker network create pandasai-network

# 在自定义网络中运行
docker run -d \
  --name pandasai-service \
  --network pandasai-network \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:latest
```

## 故障排除

### 常见问题

**1. 容器启动失败**
```bash
# 查看启动日志
docker logs pandasai-service

# 检查环境变量
docker exec pandasai-service env | grep LLM
```

**2. API密钥未配置**
```bash
# 检查配置状态
curl http://localhost:8000/config

# 重新设置环境变量
docker stop pandasai-service
docker rm pandasai-service
docker run -d \
  --name pandasai-service \
  -p 8000:8000 \
  -e LLM_API_KEY=correct_api_key \
  pandasai:latest
```

**3. 端口冲突**
```bash
# 使用不同端口
docker run -d \
  --name pandasai-service \
  -p 8080:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:latest

# 或修改容器内端口
docker run -d \
  --name pandasai-service \
  -p 8080:8080 \
  -e LLM_API_KEY=your_api_key \
  -e SERVER_PORT=8080 \
  pandasai:latest
```

**4. 权限问题**
```bash
# 检查文件权限
ls -la data/ logs/ charts/

# 修复权限
sudo chown -R $(id -u):$(id -g) data/ logs/ charts/
```

### 调试模式

启用调试模式运行：
```bash
docker run -it \
  --name pandasai-debug \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  -e PYTHONUNBUFFERED=1 \
  pandasai:latest
```

## 监控和日志

### 日志收集
```bash
# 使用 fluentd 收集日志
docker run -d \
  --name pandasai-service \
  --log-driver=fluentd \
  --log-opt fluentd-address=localhost:24224 \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:latest
```

### 健康监控
```bash
# 使用 healthcheck
docker run -d \
  --name pandasai-service \
  --health-cmd="curl -f http://localhost:8000/health || exit 1" \
  --health-interval=30s \
  --health-timeout=10s \
  --health-retries=3 \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:latest
```

通过这些配置，您可以灵活地在不同环境中部署 PandasAI 服务，确保服务的可靠性和可维护性。