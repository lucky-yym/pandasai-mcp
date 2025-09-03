#!/bin/bash

# PandasAI FastAPI-MCP Docker构建脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目信息
PROJECT_NAME="pandasai-fastapi-mcp"
IMAGE_NAME="pandasai-api"
VERSION="1.0.0"

echo -e "${BLUE}=== PandasAI FastAPI-MCP Docker构建脚本 ===${NC}"

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker未安装，请先安装Docker${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker已安装${NC}"

# 检查.env文件
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env文件不存在，正在从示例文件创建...${NC}"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${YELLOW}📝 请编辑.env文件配置您的API密钥${NC}"
    else
        echo -e "${RED}❌ .env.example文件不存在${NC}"
        exit 1
    fi
fi

# 检查requirements.txt
if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}❌ requirements.txt文件不存在${NC}"
    exit 1
fi

echo -e "${GREEN}✅ 依赖文件检查完成${NC}"

# 构建Docker镜像
echo -e "${BLUE}🔨 开始构建Docker镜像...${NC}"
docker build -t ${IMAGE_NAME}:${VERSION} -t ${IMAGE_NAME}:latest .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Docker镜像构建成功${NC}"
    echo -e "${GREEN}镜像标签: ${IMAGE_NAME}:${VERSION}, ${IMAGE_NAME}:latest${NC}"
else
    echo -e "${RED}❌ Docker镜像构建失败${NC}"
    exit 1
fi

# 显示镜像信息
echo -e "${BLUE}📊 镜像信息:${NC}"
docker images | grep ${IMAGE_NAME}

# 询问是否运行容器
echo -e "${YELLOW}是否立即运行容器? (y/n)${NC}"
read -r response

if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo -e "${BLUE}🚀 启动容器...${NC}"
    
    # 停止并删除现有容器（如果存在）
    docker stop ${PROJECT_NAME} 2>/dev/null || true
    docker rm ${PROJECT_NAME} 2>/dev/null || true
    
    # 运行新容器
    docker run -d \
        --name ${PROJECT_NAME} \
        -p 8000:8000 \
        --env-file .env \
        -v "$(pwd)/data:/app/data" \
        -v "$(pwd)/logs:/app/logs" \
        -v "$(pwd)/charts:/app/charts" \
        ${IMAGE_NAME}:latest
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ 容器启动成功${NC}"
        echo -e "${GREEN}🌐 服务地址: http://localhost:8000${NC}"
        echo -e "${GREEN}📋 健康检查: http://localhost:8000/health${NC}"
        
        # 显示容器状态
        echo -e "${BLUE}📊 容器状态:${NC}"
        docker ps | grep ${PROJECT_NAME}
        
        # 显示日志
        echo -e "${BLUE}📝 容器日志 (前20行):${NC}"
        sleep 3
        docker logs --tail 20 ${PROJECT_NAME}
    else
        echo -e "${RED}❌ 容器启动失败${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✅ 构建完成！${NC}"
echo -e "${BLUE}常用命令:${NC}"
echo -e "  查看容器状态: ${YELLOW}docker ps${NC}"
echo -e "  查看日志: ${YELLOW}docker logs ${PROJECT_NAME}${NC}"
echo -e "  停止容器: ${YELLOW}docker stop ${PROJECT_NAME}${NC}"
echo -e "  重启容器: ${YELLOW}docker restart ${PROJECT_NAME}${NC}"
echo -e "  进入容器: ${YELLOW}docker exec -it ${PROJECT_NAME} bash${NC}"