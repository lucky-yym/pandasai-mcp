# PandasAI FastAPI-MCP Docker镜像
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

# 设置LLM服务的默认环境变量
ENV LLM_API_URL=https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
ENV LLM_API_MODEL=qwen3-30b-a3b-instruct-2507
ENV LLM_TEMPERATURE=0.7
ENV SERVER_HOST=0.0.0.0
ENV SERVER_PORT=8000

# 安装系统依赖和中文字体支持
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    fontconfig \
    fonts-dejavu-core \
    fonts-liberation \
    fonts-noto-cjk \
    fonts-wqy-zenhei \
    fonts-wqy-microhei \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* \
    && fc-cache -fv

# 创建非root用户
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# 复制requirements文件
COPY --chown=app:app requirements.txt .

# 升级pip并安装Python依赖
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY --chown=app:app . .

# 设置启动脚本权限
RUN chmod +x docker-entrypoint.sh

# 配置中文字体支持
RUN python -c "import matplotlib.pyplot as plt; import matplotlib; matplotlib.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei', 'DejaVu Sans', 'Liberation Sans', 'Noto Sans CJK SC']; matplotlib.rcParams['axes.unicode_minus'] = False; print('Matplotlib 中文字体配置完成')"

# 创建必要的目录
RUN mkdir -p logs charts data/uploads

# 暴露端口
EXPOSE $SERVER_PORT

# 健康检查
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# 启动命令
CMD ["./docker-entrypoint.sh"]