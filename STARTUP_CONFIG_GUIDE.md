# PandasAI 服务启动配置指南

## 概述

现在 PandasAI 服务已支持通过启动参数配置 LLM，无需在每个请求中传递配置信息。这样可以：

- 🔒 **提高安全性**：API密钥只在启动时配置一次
- 🚀 **简化API调用**：请求参数更简洁
- 🎯 **统一配置管理**：所有配置集中在启动时处理
- 📈 **提升性能**：避免每次请求重新初始化LLM服务
- 🕰 **更好的容器化支持**：支持 Docker 环境变量配置

## 启动方式

### 1. 命令行参数

```bash
python fastapi_main.py --api-key your_api_key [其他选项]
```

**完整参数列表：**

| 参数 | 说明 | 默认值 | 示例 |
|------|------|--------|------|
| `--api-key` | LLM API密钥 | 无 | `--api-key sk-xxx` |
| `--api-url` | LLM API地址 | 阿里云地址 | `--api-url https://api.openai.com/v1/chat/completions` |
| `--api-model` | LLM模型名称 | `qwen3-30b-a3b-instruct-2507` | `--api-model qwen-turbo` |
| `--temperature` | 模型温度参数 | `0.7` | `--temperature 0.5` |
| `--host` | 服务器监听地址 | `0.0.0.0` | `--host 127.0.0.1` |
| `--port` | 服务器端口 | `8000` | `--port 8080` |

### 2. 环境变量

```bash
# 设置环境变量
export LLM_API_KEY=your_api_key
export LLM_API_URL=https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
export LLM_API_MODEL=qwen3-30b-a3b-instruct-2507

# 启动服务
python fastapi_main.py
```

**支持的环境变量：**

- `LLM_API_KEY`：API密钥
- `LLM_API_URL`：API地址
- `LLM_API_MODEL`：模型名称

### 3. 使用启动脚本

**Linux/Mac：**
```bash
chmod +x start_service.sh
./start_service.sh --api-key your_api_key
```

**Windows：**
```cmd
start_service.bat --api-key your_api_key
```

## 启动示例

### 基本启动

```bash
# 最简启动（需要设置环境变量）
export LLM_API_KEY=your_api_key
python fastapi_main.py

# 或者直接传参数
python fastapi_main.py --api-key your_api_key
```

### 自定义配置启动

```bash
# 使用不同模型和端口
python fastapi_main.py \
  --api-key your_api_key \
  --api-model qwen-turbo \
  --port 8080 \
  --temperature 0.5
```

### 生产环境启动

```bash
# 生产环境配置
python fastapi_main.py \
  --api-key your_production_api_key \
  --api-model qwen-max \
  --host 0.0.0.0 \
  --port 8000 \
  --temperature 0.3
```

## API调用变化

### 旧版本（带配置参数）

```json
{
  "data": [
    {
      "name": ["Alice", "Bob"],
      "age": [25, 30]
    }
  ],
  "query": "计算平均年龄",
  "llm_config": {
    "api_key": "your_api_key",
    "api_url": "https://api.example.com",
    "api_model": "model_name",
    "temperature": 0.7
  }
}
```

### 新版本（无需配置参数）

```json
{
  "data": [
    {
      "name": ["Alice", "Bob"],
      "age": [25, 30]
    }
  ],
  "query": "计算平均年龄"
}
```

## 配置检查

### 1. 检查配置状态

```bash
curl http://localhost:8000/config
```

**响应示例：**
```json
{
  "llm_config": {
    "api_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
    "api_model": "qwen3-30b-a3b-instruct-2507",
    "temperature": 0.7,
    "api_key_configured": true,
    "api_key_length": 48
  },
  "service_status": {
    "data_service_initialized": true,
    "service_type": "DataAnalysisService"
  },
  "startup_time": "2025-09-03T10:30:45.123456"
}
```

### 2. 检查支持的模型

```bash
curl http://localhost:8000/models
```

**响应示例：**
```json
{
  "supported_models": [
    {
      "provider": "alibaba",
      "models": [
        "qwen3-30b-a3b-instruct-2507",
        "qwen-turbo",
        "qwen-plus",
        "qwen-max"
      ]
    }
  ],
  "current_config": {
    "api_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
    "api_model": "qwen3-30b-a3b-instruct-2507",
    "temperature": 0.7,
    "api_key_configured": true
  }
}
```

## Docker 部署

### 1. 使用环境变量

```bash
docker run -d \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  -e LLM_API_MODEL=qwen-turbo \
  pandasai:cn
```

### 2. 使用启动参数

**更新 Dockerfile CMD：**
```dockerfile
CMD ["python", "fastapi_main.py", "--api-key", "$LLM_API_KEY"]
```

**或者在运行时指定：**
```bash
docker run -d \
  -p 8000:8000 \
  pandasai:cn \
  python fastapi_main.py --api-key your_api_key --port 8000
```

## Docker Compose 配置

```yaml
version: '3.8'

services:
  pandasai:
    build: .
    ports:
      - "8000:8000"
    environment:
      - LLM_API_KEY=your_api_key
      - LLM_API_MODEL=qwen3-30b-a3b-instruct-2507
      - LLM_API_URL=https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
    command: python fastapi_main.py --host 0.0.0.0 --port 8000
    volumes:
      - ./charts:/app/charts
    restart: unless-stopped
```

## 故障排除

### 1. API密钥未配置

**问题**：启动时显示"未提供API密钥"警告

**解决**：
```bash
# 方法1：环境变量
export LLM_API_KEY=your_api_key
python fastapi_main.py

# 方法2：命令行参数
python fastapi_main.py --api-key your_api_key
```

### 2. 服务初始化失败

**问题**：访问 `/analyze` 接口时返回"数据分析服务未初始化"

**解决**：
1. 检查配置状态：`curl http://localhost:8000/config`
2. 验证API密钥是否正确
3. 检查网络连接到LLM服务

### 3. 端口冲突

**问题**：启动时显示端口被占用

**解决**：
```bash
# 使用不同端口
python fastapi_main.py --api-key your_api_key --port 8080
```

### 4. 权限问题

**问题**：无法监听指定地址

**解决**：
```bash
# 只监听本地
python fastapi_main.py --api-key your_api_key --host 127.0.0.1

# 或使用sudo（不推荐）
sudo python fastapi_main.py --api-key your_api_key --port 80
```

## 安全建议

### 1. API密钥保护

- ✅ 使用环境变量存储API密钥
- ✅ 不要在代码中硬编码密钥
- ✅ 定期轮换API密钥
- ❌ 不要在日志中记录完整密钥

### 2. 网络安全

```bash
# 只允许本地访问
python fastapi_main.py --api-key your_api_key --host 127.0.0.1

# 使用反向代理（推荐生产环境）
# nginx 配置示例
location /api/ {
    proxy_pass http://127.0.0.1:8000/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

### 3. 资源限制

```bash
# 限制内存使用（Docker）
docker run -d \
  --memory=2g \
  --cpus=1.0 \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  pandasai:cn
```

## 性能优化

### 1. 模型选择

| 模型 | 速度 | 准确性 | 适用场景 |
|------|------|--------|----------|
| qwen-turbo | 快 | 中等 | 简单查询，高并发 |
| qwen3-30b-a3b-instruct-2507 | 中等 | 高 | 复杂分析，平衡性能 |
| qwen-max | 慢 | 最高 | 复杂推理，高精度要求 |

### 2. 温度参数调优

```bash
# 准确性优先（低温度）
python fastapi_main.py --api-key your_api_key --temperature 0.1

# 创造性优先（高温度）
python fastapi_main.py --api-key your_api_key --temperature 0.9

# 平衡设置（推荐）
python fastapi_main.py --api-key your_api_key --temperature 0.7
```

### 3. 并发优化

```bash
# 使用 uvicorn 的性能选项
pip install uvicorn[standard]

# 启动时指定workers
uvicorn fastapi_main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 监控和日志

### 1. 启动日志示例

```
🚀 PandasAI FastAPI 服务启动
============================================================
🔗 服务地址: http://0.0.0.0:8000
📊 API文档: http://0.0.0.0:8000/docs
🤖 LLM模型: qwen3-30b-a3b-instruct-2507
🔑 API密钥: ********
🌡️  温度参数: 0.7
============================================================
```

### 2. 运行时监控

```bash
# 健康检查
curl http://localhost:8000/health

# 配置检查
curl http://localhost:8000/config

# 服务文档
curl http://localhost:8000/docs
```

通过这些配置选项，您可以灵活地部署和管理 PandasAI 服务，确保在不同环境中都能稳定运行。