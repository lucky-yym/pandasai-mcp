@echo off
rem PandasAI FastAPI 服务启动脚本 (Windows版本)

echo 🚀 启动 PandasAI FastAPI 服务
echo ==================================

rem 检查是否设置了API密钥
if "%LLM_API_KEY%"=="" (
    echo ⚠️  警告: 未设置 LLM_API_KEY 环境变量
    echo 💡 提示: 请使用以下方式之一配置API密钥:
    echo    1. 设置环境变量: set LLM_API_KEY=your_api_key
    echo    2. 使用命令行参数: --api-key your_api_key
    echo.
)

rem 显示使用帮助
echo 📖 使用方法:
echo    python fastapi_main.py [选项]
echo.
echo 🔧 主要选项:
echo    --api-key API_KEY        LLM API密钥
echo    --api-url API_URL        LLM API地址 (默认: 阿里云)
echo    --api-model MODEL        LLM模型名称 (默认: qwen3-30b-a3b-instruct-2507)
echo    --temperature TEMP       模型温度参数 (默认: 0.7)
echo    --host HOST              服务器监听地址 (默认: 0.0.0.0)
echo    --port PORT              服务器端口 (默认: 8000)
echo.

rem 示例启动命令
echo 💡 示例启动命令:
echo    rem 使用环境变量
echo    set LLM_API_KEY=your_api_key
echo    python fastapi_main.py
echo.
echo    rem 使用命令行参数
echo    python fastapi_main.py --api-key your_api_key --port 8080
echo.
echo    rem 使用不同模型
echo    python fastapi_main.py --api-key your_api_key --api-model qwen-turbo
echo.

rem 如果提供了参数，直接启动
if "%1"=="" (
    echo 💭 提示: 运行 'python fastapi_main.py --help' 查看所有选项
    echo 📋 或者直接运行: python fastapi_main.py --api-key your_api_key
    pause
) else (
    echo 🔥 正在启动服务...
    python fastapi_main.py %*
)