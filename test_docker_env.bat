@echo off
rem Docker 构建和环境变量测试脚本 (Windows版本)

echo 🚀 开始构建支持环境变量的 Docker 镜像...

rem 构建 Docker 镜像
echo 📦 构建 Docker 镜像...
docker build -t pandasai-env:latest .

if %errorlevel% neq 0 (
    echo ❌ Docker 镜像构建失败!
    pause
    exit /b 1
)

echo ✅ Docker 镜像构建成功!

rem 停止并删除可能存在的容器
echo 🧹 清理旧容器...
docker stop pandasai-test 2>nul
docker rm pandasai-test 2>nul

rem 询问是否要运行测试
echo.
set /p choice="🧪 是否运行环境变量测试？(y/n): "
if /i "%choice%"=="y" (
    echo 🔬 正在运行环境变量测试...
    python test_docker_env.py
    goto end
)

rem 询问是否要启动服务
echo.
set /p choice="🌐 是否启动服务容器？(y/n): "
if /i "%choice%"=="y" (
    echo 📝 请输入您的 API 密钥 (或直接回车使用测试密钥):
    set /p api_key="API Key: "
    
    if "%api_key%"=="" (
        set api_key=test_api_key_for_demo
    )
    
    echo 🚀 启动服务容器...
    docker run -d ^
        --name pandasai-test ^
        -p 8000:8000 ^
        -e LLM_API_KEY=%api_key% ^
        -e LLM_API_MODEL=qwen3-30b-a3b-instruct-2507 ^
        -e LLM_TEMPERATURE=0.7 ^
        -v "%cd%\charts:/app/charts" ^
        pandasai-env:latest
    
    if %errorlevel% equ 0 (
        echo ✅ 服务启动成功!
        echo 🔗 服务地址: http://localhost:8000
        echo 📊 API文档: http://localhost:8000/docs
        echo 🔧 配置状态: http://localhost:8000/config
        echo 🎨 中文字体测试: http://localhost:8000/font_info
        echo.
        echo 📝 停止服务: docker stop pandasai-test
        echo 🧹 删除容器: docker rm pandasai-test
    ) else (
        echo ❌ 服务启动失败!
    )
)

:end
echo.
echo 🎆 操作完成!
echo 📌 提示:
echo    - 使用 docker logs pandasai-test 查看日志
echo    - 使用 docker exec -it pandasai-test bash 进入容器
echo    - 查看 charts/ 目录中的生成图表
pause