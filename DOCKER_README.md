# PandasAI FastAPI 服务 Docker 部署指南

这是一个基于 Docker 的 PandasAI 数据智能分析 API 服务部署指南，支持多 DataFrame 分析、中文图表生成和环境变量配置。

## ✨ 主要特性

- 🤖 **自然语言数据分析**：基于 PandasAI 和大语言模型
- 📊 **多 DataFrame 支持**：同时分析多个相关数据集
- 🎨 **中文图表支持**：自动生成中文图表并转换为 base64
- 🔧 **环境变量配置**：灵活的配置管理
- 🚀 **高性能异步**：基于 FastAPI 的异步服务
- 🐳 **容器化部署**：完整的 Docker 和 Docker Compose 支持

## 🚀 快速开始

### 1. 准备环境

确保您的系统已安装 Docker 和 Docker Compose：

```bash
# 检查 Docker 版本
docker --version
docker-compose --version
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp env.example .env

# 编辑配置文件，设置您的 API 密钥
nano .env  # 或使用其他编辑器
```

**重要配置项：**
```env
# LLM API 密钥 (必填)
LLM_API_KEY=your_actual_api_key_here

# LLM 配置 (可选)
LLM_API_URL=https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
LLM_API_MODEL=qwen3-30b-a3b-instruct-2507
LLM_TEMPERATURE=0.7

# 服务器配置 (可选)
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
```

### 3. 构建和运行

#### 方法一：使用 Docker Compose（推荐）

```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

#### 方法二：使用构建脚本

**Windows:**
```cmd
test_docker_env.bat
```

**Linux/Mac:**
```bash
chmod +x docker-entrypoint.sh
./test_docker_chinese.sh
```

#### 方法三：手动构建

```bash
# 构建镜像
docker build -t pandasai:latest .

# 运行容器
docker run -d \
  --name pandasai-service \
  -p 8000:8000 \
  -e LLM_API_KEY=your_api_key \
  -e LLM_API_MODEL=qwen3-30b-a3b-instruct-2507 \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/logs:/app/logs" \
  -v "$(pwd)/charts:/app/charts" \
  pandasai:latest
```

## 📋 服务信息

- **服务地址**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **配置状态**: http://localhost:8000/config
- **字体测试**: http://localhost:8000/font_info
- **示例数据**: http://localhost:8000/sample_data

## 🔧 管理命令

### 容器管理
```bash
# 查看运行状态
docker ps

# 查看日志
docker logs pandasai-service

# 实时查看日志
docker logs -f pandasai-service

# 进入容器
docker exec -it pandasai-service bash

# 重启容器
docker restart pandasai-service

# 停止容器
docker stop pandasai-service

# 删除容器
docker rm pandasai-service
```

### 镜像管理
```bash
# 查看镜像
docker images | grep pandasai

# 删除镜像
docker rmi pandasai:latest

# 清理未使用的镜像
docker image prune
```

## 📊 API 使用示例

### 健康检查
```bash
curl http://localhost:8000/health
```

### 配置状态检查
```bash
curl http://localhost:8000/config
```

### 多 DataFrame 数据分析（新功能）
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "data": [
      {
        "EmployeeID": [1, 2, 3, 4, 5],
        "Name": ["张三", "李四", "王五", "赵六", "钱七"],
        "Department": ["研发", "销售", "研发", "市场", "财务"]
      },
      {
        "EmployeeID": [1, 2, 3, 4, 5],
        "Salary": [8000, 6000, 9000, 7000, 5500]
      }
    ],
    "query": "哪个部门的平均工资最高？请生成对比图表"
  }'
```

### 中文图表测试
```bash
curl http://localhost:8000/font_info
```

## 📁 目录结构

```
.
├── Dockerfile                    # Docker 镜像定义
├── docker-compose.yml            # Docker Compose 配置
├── docker-entrypoint.sh           # 容器启动脚本
├── env.example                   # 环境变量模板
├── .dockerignore                 # Docker 构建忽略文件
├── requirements.txt              # Python 依赖
├── fastapi_main.py               # 主应用文件
├── data_analysis_service.py      # 数据分析服务
├── ali_llm.py                    # 阿里云 LLM 适配器
├── font_config.py                # 中文字体配置
├── test_*.py                     # 各种测试脚本
├── *.md                          # 文档文件
├── data/                         # 数据目录（持久化）
├── logs/                         # 日志目录（持久化）
└── charts/                       # 图表目录（持久化）
```

## 🔒 安全配置

### 环境变量管理
- ✅ 生产环境中请勿将 `.env` 文件提交到代码仓库
- ✅ 使用 Docker secrets 或环境变量管理工具
- ✅ 定期轮换 API 密钥
- ✅ API 密钥通过环境变量传递，不暴露在镜像中

### 网络安全
```yaml
# 仅内网访问的 docker-compose 配置
services:
  pandasai-api:
    ports:
      - "127.0.0.1:8000:8000"  # 仅本地访问
```

### 资源限制
```yaml
services:
  pandasai-api:
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
        reservations:
          memory: 1G
          cpus: '0.5'
```

## 🐛 故障排除

### 常见问题

1. **容器启动失败**
   ```bash
   # 查看详细日志
   docker logs pandasai-service
   
   # 检查环境变量配置
   docker exec -it pandasai-service env | grep LLM
   
   # 检查配置状态
   curl http://localhost:8000/config
   ```

2. **API 密钥问题**
   ```bash
   # 检查 API 密钥配置
   curl http://localhost:8000/config
   
   # 重新设置环境变量
   docker stop pandasai-service
   docker rm pandasai-service
   export LLM_API_KEY=your_correct_api_key
   docker-compose up -d
   ```

3. **端口冲突**
   ```bash
   # 使用其他端口
   export SERVER_PORT=8080
   docker-compose up -d
   
   # 或直接指定端口
   docker run -p 8080:8000 pandasai:latest
   ```

4. **中文字体问题**
   ```bash
   # 测试中文字体
   curl http://localhost:8000/font_info
   
   # 进入容器检查字体
   docker exec -it pandasai-service fc-list :lang=zh
   ```

5. **数据分析失败**
   ```bash
   # 检查服务状态
   curl http://localhost:8000/config
   
   # 查看分析日志
   docker logs pandasai-service | grep -i error
   ```

### 性能优化

1. **选择合适的模型**
   ```bash
   # 快速模型（推荐开发环境）
   export LLM_API_MODEL=qwen-turbo
   
   # 平衡模型（推荐生产环境）
   export LLM_API_MODEL=qwen3-30b-a3b-instruct-2507
   
   # 高精度模型（复杂分析）
   export LLM_API_MODEL=qwen-max
   ```

2. **调整温度参数**
   ```bash
   # 保守输出（更准确）
   export LLM_TEMPERATURE=0.1
   
   # 平衡输出
   export LLM_TEMPERATURE=0.7
   
   # 创新输出（更多样）
   export LLM_TEMPERATURE=0.9
   ```

## 📈 监控和日志

### 健康检查
```bash
# 容器健康状态
docker inspect pandasai-service | grep Health

# 应用健康检查
curl -f http://localhost:8000/health

# 配置状态检查
curl http://localhost:8000/config
```

### 日志管理
```bash
# 实时日志
docker logs -f pandasai-service

# 日志轮转配置
docker run --log-driver json-file --log-opt max-size=10m --log-opt max-file=3

# 查看分析日志
docker exec -it pandasai-service cat /app/logs/analysis.log
```

### 图表管理
```bash
# 查看生成的图表
ls -la charts/

# 清理临时图表
docker exec -it pandasai-service find /app/charts -name "*.png" -mtime +7 -delete
```

## 🚢 生产部署建议

### 1. 使用 Docker Swarm 或 Kubernetes
```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  pandasai-api:
    deploy:
      replicas: 3
      update_config:
        parallelism: 1
        delay: 10s
      restart_policy:
        condition: on-failure
```

### 2. 使用反向代理
```nginx
# nginx.conf
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 3. 数据持久化
```yaml
services:
  pandasai-api:
    volumes:
      - pandasai-data:/app/data
      - pandasai-logs:/app/logs
      - pandasai-charts:/app/charts

volumes:
  pandasai-data:
    driver: local
  pandasai-logs:
    driver: local
  pandasai-charts:
    driver: local
```

### 4. 备份策略
```bash
# 备份数据卷
docker run --rm -v pandasai-data:/data -v $(pwd):/backup alpine tar czf /backup/pandasai-backup.tar.gz /data

# 恢复数据卷
docker run --rm -v pandasai-data:/data -v $(pwd):/backup alpine tar xzf /backup/pandasai-backup.tar.gz -C /
```

## 🔧 高级配置

### 多环境部署
```bash
# 开发环境
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# 生产环境
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### 集成外部服务
```yaml
services:
  pandasai-api:
    depends_on:
      - redis
      - postgres
  
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
  
  postgres:
    image: postgres:14
    environment:
      POSTGRES_DB: pandasai
      POSTGRES_USER: pandasai
      POSTGRES_PASSWORD: ${DB_PASSWORD}
```

## 📞 支持和反馈

### 故障诊断步骤
1. 检查 Docker 和 Docker Compose 版本
2. 验证环境变量配置（`curl http://localhost:8000/config`）
3. 检查网络连接和端口占用
4. 验证 API 密钥有效性
5. 查看容器日志（`docker logs pandasai-service`）
6. 测试中文字体配置（`curl http://localhost:8000/font_info`）

### 性能基准
- **响应时间**：简单查询 < 2s，复杂分析 < 10s
- **内存使用**：基础运行 ~500MB，分析时 ~1-2GB
- **并发支持**：建议配置 2-4 个副本

### 更新日志
- **v2.0.0**: 支持多 DataFrame 分析
- **v2.1.0**: 添加中文图表支持
- **v2.2.0**: 环境变量配置重构
- **v2.3.0**: 结果类型智能处理

---

**构建时间**: 2025-09-03  
**Docker 镜像**: pandasai:latest  
**基础镜像**: python:3.11-slim  
**支持架构**: amd64, arm64