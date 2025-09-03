# 中文字体支持配置指南

## 概述

本项目已经配置了完整的中文字体支持，确保生成的图表能够正确显示中文字符。无论是在本地开发环境还是Docker容器中，都能正常显示中文图表。

主要特性：
- 🎨 **完整中文支持**：支持所有中文字符显示
- 📊 **图表自动转换**：生成的中文图表自动转为 base64 格式
- 🔃 **智能字体降级**：自动检测并使用可用的中文字体
- 🐳 **Docker 完整支持**：在 Docker 容器中完全支持中文显示

## 主要修改

### 1. Dockerfile 修改

在 `Dockerfile` 中添加了以下中文字体支持：

```dockerfile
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
```

### 2. 字体配置模块

创建了 `font_config.py` 模块来自动配置中文字体：

- **支持的字体**：文泉驿正黑、思源黑体、等多种中文字体
- **自动检测**：自动检测可用的中文字体
- **降级支持**：如果中文字体不可用，提供备用方案

### 3. 依赖更新

在 `requirements.txt` 中添加了绘图相关的库：

```txt
# 绘图和图表库
matplotlib>=3.7.0
seaborn>=0.12.0
plotly>=5.15.0
kaleido>=0.2.1
```

### 4. API接口

添加了字体检查接口 `/font_info`，可以：

- 查看当前字体配置
- 生成测试图表验证中文显示
- 返回base64编码的测试图片

## 使用方法

### 本地开发

1. **安装依赖**：
   ```bash
   pip install -r requirements.txt
   ```

2. **测试中文字体**：
   ```bash
   python test_chinese_font.py
   ```

3. **启动服务**：
   ```bash
   python fastapi_main.py
   ```

4. **检查字体配置**：
   访问 `http://localhost:8000/font_info`

### Docker 部署

1. **构建镜像**：
   ```bash
   docker build -t pandasai-chinese:latest .
   ```

2. **运行测试** (Windows)：
   ```bash
   test_docker_chinese.bat
   ```

3. **运行测试** (Linux/Mac)：
   ```bash
   chmod +x test_docker_chinese.sh
   ./test_docker_chinese.sh
   ```

4. **启动容器**：
   ```bash
   docker run -p 8000:8000 -v "$(pwd)/charts:/app/charts" pandasai-chinese:latest
   ```

## 测试验证

### 1. 字体配置检查

访问以下API端点检查字体配置：

```bash
curl http://localhost:8000/font_info
```

返回内容包括：
- 当前字体配置信息
- 测试图表的base64编码
- 配置状态

### 2. 图表生成测试

运行测试脚本生成包含中文的图表：

```bash
python test_chinese_font.py
```

会生成以下测试图表：
- `chinese_font_test.png` - 柱状图和饼图
- `chinese_line_chart.png` - 折线图

### 3. API集成测试

使用多DataFrame功能生成包含中文的分析图表：

```python
import requests

data = {
    "data": [
        {
            "部门": ["销售部", "研发部", "市场部", "人事部"],
            "员工数": [15, 20, 8, 5]
        },
        {
            "部门": ["销售部", "研发部", "市场部", "人事部"],
            "销售额": [500, 300, 200, 100]
        }
    ],
    "query": "生成各部门销售额对比图表"
}

response = requests.post("http://localhost:8000/analyze", json=data)
```

## 支持的中文字体

项目配置了以下中文字体（按优先级排序）：

1. **WenQuanYi Zen Hei** - 文泉驿正黑
2. **WenQuanYi Micro Hei** - 文泉驿微米黑
3. **Noto Sans CJK SC** - 思源黑体简体中文
4. **DejaVu Sans** - 备用字体
5. **Liberation Sans** - 备用字体
6. **Arial Unicode MS** - Windows备用字体
7. **SimHei** - Windows中文字体
8. **Microsoft YaHei** - 微软雅黑

## 故障排除

### 1. 中文显示为方框

**问题**：图表中中文显示为方框或乱码

**解决方案**：
1. 检查字体是否正确安装：访问 `/font_info` 接口
2. 运行字体测试：`python test_chinese_font.py`
3. 重新构建Docker镜像

### 2. 字体配置失败

**问题**：启动时显示字体配置错误

**解决方案**：
1. 确保安装了所需的字体包
2. 检查matplotlib版本是否兼容
3. 查看应用日志获取详细错误信息

### 3. Docker容器中字体缺失

**问题**：容器中无法显示中文

**解决方案**：
1. 确保Dockerfile包含字体安装步骤
2. 重新构建镜像：`docker build --no-cache -t pandasai-chinese:latest .`
3. 检查容器内字体：`docker exec -it <container> fc-list :lang=zh`

## 性能考虑

1. **字体加载**：首次使用时可能需要额外时间加载字体
2. **图表生成**：包含中文的图表生成可能稍慢
3. **内存使用**：字体文件会占用一定内存空间

## 最佳实践

1. **测试验证**：部署前务必运行字体测试
2. **字体备份**：配置多个备用字体确保兼容性
3. **性能监控**：监控图表生成的性能表现
4. **定期更新**：定期更新字体库和绘图库

## 相关文件

- `Dockerfile` - Docker镜像构建配置
- `font_config.py` - 字体配置模块
- `test_chinese_font.py` - 字体测试脚本
- `test_docker_chinese.bat` - Windows构建测试脚本
- `test_docker_chinese.sh` - Linux/Mac构建测试脚本
- `requirements.txt` - Python依赖配置

通过以上配置，您的PandasAI项目现在完全支持中文图表生成！