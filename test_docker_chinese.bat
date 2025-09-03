@echo off
rem Docker 构建和中文字体测试脚本 (Windows版本)

echo 🚀 开始构建支持中文字体的 Docker 镜像...

rem 构建 Docker 镜像
echo 📦 构建 Docker 镜像...
docker build -t pandasai-chinese:latest .

if %errorlevel% neq 0 (
    echo ❌ Docker 镜像构建失败!
    pause
    exit /b 1
)

echo ✅ Docker 镜像构建成功!

rem 运行容器测试中文字体
echo.
echo 🔍 测试中文字体配置...
docker run --rm -v "%cd%\charts:/app/charts" pandasai-chinese:latest python test_chinese_font.py

if %errorlevel% neq 0 (
    echo ❌ 中文字体测试失败!
) else (
    echo ✅ 中文字体测试完成!
    echo 📊 检查 charts\ 目录中的测试图片
)

rem 询问是否启动服务
echo.
set /p choice="🌐 是否启动服务容器？(y/n): "
if /i "%choice%"=="y" (
    echo 💡 使用 Ctrl+C 停止容器
    docker run --rm -p 8000:8000 -v "%cd%\charts:/app/charts" pandasai-chinese:latest
)

echo.
echo 🎯 测试完成!
echo 📝 访问 http://localhost:8000/font_info 查看字体配置信息
echo 📊 访问 http://localhost:8000/docs 查看 API 文档
pause