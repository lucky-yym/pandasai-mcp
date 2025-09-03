@echo off
REM PandasAI FastAPI-MCP Docker构建脚本 (Windows)

setlocal

REM 项目信息
set PROJECT_NAME=pandasai-fastapi-mcp
set IMAGE_NAME=pandasai-api
set VERSION=1.0.0

echo === PandasAI FastAPI-MCP Docker构建脚本 ===

REM 检查Docker是否安装
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker未安装，请先安装Docker Desktop
    pause
    exit /b 1
)

echo ✅ Docker已安装

REM 检查.env文件
if not exist ".env" (
    echo ⚠️  .env文件不存在，正在从示例文件创建...
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo 📝 请编辑.env文件配置您的API密钥
    ) else (
        echo ❌ .env.example文件不存在
        pause
        exit /b 1
    )
)

REM 检查requirements.txt
if not exist "requirements.txt" (
    echo ❌ requirements.txt文件不存在
    pause
    exit /b 1
)

echo ✅ 依赖文件检查完成

REM 构建Docker镜像
echo 🔨 开始构建Docker镜像...
docker build -t %IMAGE_NAME%:%VERSION% -t %IMAGE_NAME%:latest .

if errorlevel 1 (
    echo ❌ Docker镜像构建失败
    pause
    exit /b 1
)

echo ✅ Docker镜像构建成功
echo 镜像标签: %IMAGE_NAME%:%VERSION%, %IMAGE_NAME%:latest

REM 显示镜像信息
echo 📊 镜像信息:
docker images | findstr %IMAGE_NAME%

REM 询问是否运行容器
set /p response=是否立即运行容器? (y/n): 

if /i "%response%"=="y" (
    echo 🚀 启动容器...
    
    REM 停止并删除现有容器（如果存在）
    docker stop %PROJECT_NAME% 2>nul
    docker rm %PROJECT_NAME% 2>nul
    
    REM 运行新容器
    docker run -d ^
        --name %PROJECT_NAME% ^
        -p 8000:8000 ^
        --env-file .env ^
        -v "%cd%\data:/app/data" ^
        -v "%cd%\logs:/app/logs" ^
        -v "%cd%\charts:/app/charts" ^
        %IMAGE_NAME%:latest
    
    if errorlevel 1 (
        echo ❌ 容器启动失败
        pause
        exit /b 1
    )
    
    echo ✅ 容器启动成功
    echo 🌐 服务地址: http://localhost:8000
    echo 📋 健康检查: http://localhost:8000/health
    
    REM 显示容器状态
    echo 📊 容器状态:
    docker ps | findstr %PROJECT_NAME%
    
    REM 等待几秒然后显示日志
    echo 📝 容器日志 (前20行):
    timeout /t 3 /nobreak >nul
    docker logs --tail 20 %PROJECT_NAME%
)

echo ✅ 构建完成！
echo 常用命令:
echo   查看容器状态: docker ps
echo   查看日志: docker logs %PROJECT_NAME%
echo   停止容器: docker stop %PROJECT_NAME%
echo   重启容器: docker restart %PROJECT_NAME%
echo   进入容器: docker exec -it %PROJECT_NAME% bash

pause