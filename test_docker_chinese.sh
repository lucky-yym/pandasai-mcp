#!/bin/bash

# Docker 构建和中文字体测试脚本

echo "🚀 开始构建支持中文字体的 Docker 镜像..."

# 构建 Docker 镜像
echo "📦 构建 Docker 镜像..."
docker build -t pandasai-chinese:latest .

if [ $? -eq 0 ]; then
    echo "✅ Docker 镜像构建成功!"
else
    echo "❌ Docker 镜像构建失败!"
    exit 1
fi

# 运行容器测试中文字体
echo ""
echo "🔍 测试中文字体配置..."
docker run --rm -v "$(pwd)/charts:/app/charts" pandasai-chinese:latest python test_chinese_font.py

if [ $? -eq 0 ]; then
    echo "✅ 中文字体测试完成!"
    echo "📊 检查 charts/ 目录中的测试图片"
else
    echo "❌ 中文字体测试失败!"
fi

# 启动服务容器（可选）
echo ""
echo "🌐 启动服务容器..."
echo "💡 使用 Ctrl+C 停止容器"
docker run --rm -p 8000:8000 -v "$(pwd)/charts:/app/charts" pandasai-chinese:latest

echo ""
echo "🎯 测试完成!"
echo "📝 访问 http://localhost:8000/font_info 查看字体配置信息"
echo "📊 访问 http://localhost:8000/docs 查看 API 文档"