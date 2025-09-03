#!/bin/bash

# Docker 容器启动脚本
# 根据环境变量构建启动参数并启动 PandasAI 服务

set -e

echo "🚀 PandasAI Docker 容器启动"
echo "================================"

# 检查必需的环境变量
if [ -z "$LLM_API_KEY" ]; then
    echo "⚠️  警告: LLM_API_KEY 环境变量未设置"
    echo "💡 容器将以有限功能模式运行"
    echo "💡 请设置 LLM_API_KEY 环境变量以启用完整功能"
else
    echo "✅ LLM_API_KEY 已配置"
fi

# 设置默认值
LLM_API_URL=${LLM_API_URL:-"https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"}
LLM_API_MODEL=${LLM_API_MODEL:-"qwen3-30b-a3b-instruct-2507"}
LLM_TEMPERATURE=${LLM_TEMPERATURE:-"0.7"}
SERVER_HOST=${SERVER_HOST:-"0.0.0.0"}
SERVER_PORT=${SERVER_PORT:-"8000"}

# 显示配置信息
echo "🔧 服务配置:"
echo "   API URL: $LLM_API_URL"
echo "   模型: $LLM_API_MODEL"
echo "   温度: $LLM_TEMPERATURE"
echo "   监听地址: $SERVER_HOST:$SERVER_PORT"
echo "   API密钥: $([ -n "$LLM_API_KEY" ] && echo "已配置(${#LLM_API_KEY}字符)" || echo "未配置")"
echo "================================"

# 构建启动参数
ARGS=""

# 添加API密钥参数（如果提供）
if [ -n "$LLM_API_KEY" ]; then
    ARGS="$ARGS --api-key $LLM_API_KEY"
fi

# 添加其他参数
ARGS="$ARGS --api-url $LLM_API_URL"
ARGS="$ARGS --api-model $LLM_API_MODEL"
ARGS="$ARGS --temperature $LLM_TEMPERATURE"
ARGS="$ARGS --host $SERVER_HOST"
ARGS="$ARGS --port $SERVER_PORT"

# 显示最终启动命令
echo "🔥 启动命令: python fastapi_main.py $ARGS"
echo "================================"

# 启动服务
exec python fastapi_main.py $ARGS