# PandasAI 数据智能分析服务

<div align="center">

![PandasAI Logo](https://img.shields.io/badge/PandasAI-v3.0.0b2-blue?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-brightgreen?style=for-the-badge)

**🤖 通过自然语言进行数据分析的智能服务**

[快速开始](#-快速开始) • [功能特性](#-功能特性) • [API文档](#-api-文档) • [部署指南](#-部署指南) • [开发文档](#-开发文档)

</div>

---

## 📋 项目概述

PandasAI 数据智能分析服务是一个基于 FastAPI 和 PandasAI 构建的现代化数据分析 API 服务，集成了大语言模型（LLM）能力，让用户可以通过自然语言与数据进行交互，极大简化了数据分析流程。

### 🎯 目标用户
- 📊 **数据分析师**：快速进行数据探索和分析
- 🧠 **AI 开发人员**：集成智能数据分析能力
- 🔧 **后端开发者**：提供数据分析 API 服务

## ✨ 功能特性

### 🔥 核心功能
- 🤖 **自然语言数据分析**：使用自然语言描述分析需求
- 📊 **多 DataFrame 支持**：同时分析多个相关数据集
- 🎨 **智能图表生成**：自动生成各种类型的数据可视化图表
- 🀄 **完美中文支持**：原生支持中文字体和中文分析
- 🔄 **结果类型智能处理**：自动识别并处理不同类型的分析结果

### 🛠️ 技术特性
- ⚡ **高性能异步**：基于 FastAPI 的异步架构
- 🐳 **容器化部署**：完整的 Docker 和 Docker Compose 支持
- 🔧 **环境变量配置**：灵活的配置管理
- 📦 **模块化设计**：清晰的架构和可扩展性
- 🔒 **安全可靠**：API 密钥安全管理

### 🌟 高级功能
- 📈 **结构化响应**：智能的结果类型识别和处理
- 🖼️ **图片 Base64 转换**：自动处理图表文件
- 🗂️ **多数据源联合分析**：跨数据集的复杂分析
- 📝 **完整的 API 文档**：自动生成的交互式文档

## 🚀 快速开始

### 方法一：Docker 部署（推荐）

```bash
# 1. 克隆项目
git clone <repository-url>
cd pandasai-test

# 2. 配置环境变量
cp env.example .env
# 编辑 .env 文件，设置您的 LLM_API_KEY

# 3. 启动服务
docker-compose up -d

# 4. 访问服务
curl http://localhost:8000/health
```

### 方法二：本地开发

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置启动参数
python fastapi_main.py --api-key your_api_key

# 3. 访问服务
curl http://localhost:8000/health
```

### 🎯 快速测试

```bash
# 健康检查
curl http://localhost:8000/health

# 配置状态检查
curl http://localhost:8000/config

# 多DataFrame数据分析示例
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "data": [
      {
        "员工": ["张三", "李四", "王五"],
        "部门": ["研发", "销售", "研发"],
        "工龄": [3, 5, 2]
      },
      {
        "员工": ["张三", "李四", "王五"],
        "工资": [8000, 6000, 7500]
      }
    ],
    "query": "分析各部门的平均工资，并生成对比图表"
  }'
```

## 📚 API 文档

### 主要接口

| 接口 | 方法 | 说明 | 文档 |
|------|------|------|------|
| `/analyze` | POST | 数据分析主接口 | [详细说明](#analyze-接口) |
| `/health` | GET | 健康检查 | [详细说明](#health-接口) |
| `/config` | GET | 配置状态查询 | [详细说明](#config-接口) |
| `/models` | GET | 支持的模型列表 | [详细说明](#models-接口) |
| `/font_info` | GET | 中文字体测试 | [详细说明](#font_info-接口) |
| `/sample_data` | GET | 示例数据格式 | [详细说明](#sample_data-接口) |

### 📖 交互式文档
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🏗️ 部署指南

### 🐳 Docker 部署

详细的 Docker 部署指南请参考：[DOCKER_README.md](./DOCKER_README.md)

**快速部署**：
```bash
# 使用环境变量
export LLM_API_KEY=your_api_key
docker-compose up -d
```

**完整配置**：
```bash
# 使用 .env 文件
cp env.example .env
# 编辑 .env 文件
docker-compose up -d
```

### 🌐 本地开发

详细的启动配置指南请参考：[STARTUP_CONFIG_GUIDE.md](./STARTUP_CONFIG_GUIDE.md)

**命令行启动**：
```bash
python fastapi_main.py --api-key your_api_key --port 8000
```

**环境变量启动**：
```bash
export LLM_API_KEY=your_api_key
python fastapi_main.py
```

## 📖 开发文档

### 📋 功能指南
- [多 DataFrame 分析指南](./MULTIPLE_DATAFRAMES_GUIDE.md)
- [结果类型处理指南](./RESULT_TYPES_GUIDE.md)
- [中文字体配置指南](./CHINESE_FONT_GUIDE.md)
- [Docker 环境变量指南](./DOCKER_ENV_GUIDE.md)

### 🔧 技术文档
- [启动配置指南](./STARTUP_CONFIG_GUIDE.md)
- [Docker 部署指南](./DOCKER_README.md)

### 🧪 测试脚本
- [多 DataFrame 功能测试](./test_multiple_dataframes.py)
- [结果类型处理测试](./test_result_types.py)
- [中文字体测试](./test_chinese_font.py)
- [Docker 环境变量测试](./test_docker_env.py)
- [启动配置测试](./test_startup_config.py)

## 🏛️ 项目架构

### 📁 目录结构
```
pandasai-test/
├── 📄 核心文件
│   ├── fastapi_main.py              # FastAPI 主应用
│   ├── data_analysis_service.py     # 数据分析服务
│   ├── ali_llm.py                   # 阿里云 LLM 适配器
│   └── font_config.py               # 中文字体配置
├── 🐳 Docker 配置
│   ├── Dockerfile                   # Docker 镜像定义
│   ├── docker-compose.yml           # Docker Compose 配置
│   ├── docker-entrypoint.sh         # 容器启动脚本
│   └── env.example                  # 环境变量模板
├── 🧪 测试脚本
│   ├── test_*.py                    # 各种功能测试
│   ├── test_*.bat                   # Windows 测试脚本
│   └── test_*.sh                    # Linux 测试脚本
├── 📚 文档
│   ├── README.md                    # 项目总文档
│   ├── *_GUIDE.md                   # 各种功能指南
│   └── DOCKER_README.md             # Docker 部署指南
├── 📦 配置文件
│   ├── requirements.txt             # Python 依赖
│   ├── .dockerignore               # Docker 忽略文件
│   └── build.*                     # 构建脚本
└── 📂 数据目录
    ├── data/                       # 数据文件
    ├── logs/                       # 日志文件
    └── charts/                     # 生成的图表
```

### 🔄 架构设计

```mermaid
graph TB
    A[用户请求] --> B[FastAPI 路由]
    B --> C[数据分析服务]
    C --> D[PandasAI 引擎]
    D --> E[LLM 模型]
    D --> F[结果处理器]
    F --> G{结果类型}
    G -->|图表| H[Base64 转换]
    G -->|数据| I[结构化处理]
    G -->|文本| J[直接返回]
    H --> K[删除临时文件]
    I --> L[返回结构化数据]
    J --> L
    K --> L
    L --> M[API 响应]
```

## 🔧 配置说明

### 环境变量配置

| 变量名 | 必需 | 默认值 | 说明 |
|--------|------|--------|------|
| `LLM_API_KEY` | ✅ | - | LLM API 密钥 |
| `LLM_API_URL` | ❌ | 阿里云地址 | LLM API 地址 |
| `LLM_API_MODEL` | ❌ | qwen3-30b-a3b-instruct-2507 | LLM 模型名称 |
| `LLM_TEMPERATURE` | ❌ | 0.7 | 模型温度参数 |
| `SERVER_HOST` | ❌ | 0.0.0.0 | 服务器监听地址 |
| `SERVER_PORT` | ❌ | 8000 | 服务器端口 |

### 启动参数配置

```bash
python fastapi_main.py \
  --api-key your_api_key \
  --api-model qwen-turbo \
  --temperature 0.5 \
  --host 0.0.0.0 \
  --port 8000
```

## 🧪 功能测试

### 自动化测试

```bash
# 测试多 DataFrame 功能
python test_multiple_dataframes.py

# 测试结果类型处理
python test_result_types.py

# 测试中文字体支持
python test_chinese_font.py

# 测试 Docker 环境变量
python test_docker_env.py

# 测试启动配置
python test_startup_config.py
```

### 手动测试

```bash
# 健康检查
curl http://localhost:8000/health

# 配置状态
curl http://localhost:8000/config

# 中文字体测试
curl http://localhost:8000/font_info

# 简单数据分析
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "data": [{"产品": ["A", "B"], "销量": [100, 200]}],
    "query": "计算总销量"
  }'
```

## 🚨 故障排除

### 常见问题

1. **API 密钥未配置**
   ```bash
   # 检查配置状态
   curl http://localhost:8000/config
   
   # 设置环境变量
   export LLM_API_KEY=your_api_key
   ```

2. **中文字体显示问题**
   ```bash
   # 测试中文字体
   curl http://localhost:8000/font_info
   
   # Docker 中安装字体
   docker exec -it container_name fc-list :lang=zh
   ```

3. **端口冲突**
   ```bash
   # 使用不同端口
   python fastapi_main.py --api-key your_key --port 8080
   ```

4. **Docker 构建失败**
   ```bash
   # 清理 Docker 缓存
   docker system prune -a
   
   # 重新构建
   docker build --no-cache -t pandasai:latest .
   ```

### 性能优化

1. **模型选择**
   - `qwen-turbo`: 快速响应，适合简单查询
   - `qwen3-30b-a3b-instruct-2507`: 平衡性能，推荐使用
   - `qwen-max`: 最高精度，适合复杂分析

2. **资源配置**
   ```yaml
   # docker-compose.yml
   services:
     pandasai-api:
       deploy:
         resources:
           limits:
             memory: 2G
             cpus: '1.0'
   ```

## 🤝 贡献指南

### 开发环境设置

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd pandasai-test
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **配置环境**
   ```bash
   cp env.example .env
   # 编辑 .env 文件
   ```

4. **运行测试**
   ```bash
   python -m pytest tests/
   ```

### 提交规范

- 🐛 `fix:` 修复 bug
- ✨ `feat:` 新增功能
- 📚 `docs:` 文档更新
- 🎨 `style:` 代码格式化
- ♻️ `refactor:` 代码重构
- ⚡ `perf:` 性能优化
- 🧪 `test:` 测试相关

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [PandasAI](https://github.com/gventuri/pandas-ai) - 强大的数据分析引擎
- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的 Python Web 框架
- [阿里云 DashScope](https://dashscope.aliyun.com/) - 大语言模型服务

## 📞 支持与反馈

- 📧 **邮件支持**: support@example.com
- 💬 **问题反馈**: [GitHub Issues](https://github.com/your-repo/issues)
- 📖 **文档**: [在线文档](https://your-docs-url.com)
- 🗨️ **讨论**: [GitHub Discussions](https://github.com/your-repo/discussions)

---

<div align="center">

**⭐ 如果这个项目对您有帮助，请给我们一个 Star！**

Made with ❤️ by PandasAI Team

</div>