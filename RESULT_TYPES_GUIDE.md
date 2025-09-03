# 结果类型处理功能使用指南

## 功能概述

现在 PandasAI 服务支持根据分析结果的类型进行智能处理，不再简单返回字符串，而是返回结构化的数据，特别是对图表类型会自动转换为 base64 格式并删除临时文件。

> **新特性**：服务现已使用启动参数配置启动，无需在每个请求中传递 llm_config。

## API 响应格式

### 基础响应结构

```json
{
  "success": true,
  "result": {
    "type": "chart|dataframe|numeric|text|error",
    "data": "根据类型变化的数据",
    "query": "原始查询内容"
  },
  "execution_time": 2.45,
  "timestamp": "2025-09-03T10:30:45.123456"
}
```

## 支持的结果类型

### 1. 图表类型 (chart)

当 PandasAI 生成图表时，系统会：
- 自动检测图片文件路径
- 将图片转换为 base64 字符串
- 删除原始临时文件
- 返回 data URL 格式

**响应示例：**
```json
{
  "type": "chart",
  "data": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
  "query": "创建销售趋势图",
  "original_path": "/tmp/chart_123.png"
}
```

**客户端处理：**
```javascript
if (result.type === 'chart') {
  // 直接使用 data 字段作为 img src
  document.getElementById('chart').src = result.data;
  
  // 或者下载图片
  const link = document.createElement('a');
  link.href = result.data;
  link.download = 'chart.png';
  link.click();
}
```

### 2. 数据框类型 (dataframe)

当结果是 pandas DataFrame 时，返回结构化数据：

**响应示例：**
```json
{
  "type": "dataframe",
  "data": {
    "columns": ["部门", "人数", "平均工资"],
    "values": [
      ["销售", 15, 65000],
      ["研发", 25, 75000]
    ],
    "index": [0, 1],
    "dtypes": {
      "部门": "object",
      "人数": "int64",
      "平均工资": "float64"
    }
  },
  "query": "按部门统计人数和平均工资"
}
```

**客户端处理：**
```javascript
if (result.type === 'dataframe') {
  const { columns, values } = result.data;
  
  // 创建表格
  const table = document.createElement('table');
  
  // 添加表头
  const header = table.createTHead();
  const headerRow = header.insertRow();
  columns.forEach(col => {
    const th = document.createElement('th');
    th.textContent = col;
    headerRow.appendChild(th);
  });
  
  // 添加数据行
  const tbody = table.createTBody();
  values.forEach(row => {
    const tr = tbody.insertRow();
    row.forEach(cell => {
      const td = tr.insertCell();
      td.textContent = cell;
    });
  });
}
```

### 3. 数值类型 (numeric)

当结果是单个数值时：

**响应示例：**
```json
{
  "type": "numeric",
  "data": 150000.75,
  "query": "计算总销售额"
}
```

**客户端处理：**
```javascript
if (result.type === 'numeric') {
  const value = result.data;
  const formatted = new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY'
  }).format(value);
  
  document.getElementById('result').textContent = formatted;
}
```

### 4. 文本类型 (text)

当结果是文本分析时：

**响应示例：**
```json
{
  "type": "text",
  "data": "根据数据分析，销售部门的业绩表现最佳...",
  "query": "分析各部门业绩"
}
```

**客户端处理：**
```javascript
if (result.type === 'text') {
  document.getElementById('analysis').innerHTML = 
    result.data.replace(/\n/g, '<br>');
}
```

### 5. 错误类型 (error)

当分析失败时：

**响应示例：**
```json
{
  "type": "error",
  "data": "API密钥无效",
  "query": "分析销售数据",
  "fallback": "基础统计信息..."
}
```

**客户端处理：**
```javascript
if (result.type === 'error') {
  console.error('分析失败:', result.data);
  
  // 显示降级结果（如果有）
  if (result.fallback) {
    document.getElementById('fallback').textContent = result.fallback;
  }
}
```

## 客户端集成示例

### Python 客户端

```python
import requests
import base64

class PandasAIClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def analyze(self, data, query, llm_config=None):
        response = requests.post(f"{self.base_url}/analyze", json={
            "data": data,
            "query": query,
            "llm_config": llm_config or {}
        })
        return response.json()
    
    def handle_result(self, response):
        if not response.get('success'):
            return {"error": response.get('error')}
        
        result = response['result']
        result_type = result['type']
        
        if result_type == 'chart':
            # 保存图表
            base64_data = result['data'].split(',')[1]
            with open('chart.png', 'wb') as f:
                f.write(base64.b64decode(base64_data))
            return {"chart_saved": "chart.png"}
        
        elif result_type == 'dataframe':
            # 转换为 pandas DataFrame
            import pandas as pd
            data = result['data']
            df = pd.DataFrame(data['values'], columns=data['columns'])
            return {"dataframe": df}
        
        else:
            return {"data": result['data'], "type": result_type}

# 使用示例
client = PandasAIClient()
response = client.analyze([{"sales": [100, 200, 300]}], "创建销售图表")
result = client.handle_result(response)
```

### JavaScript 客户端

```javascript
class PandasAIClient {
    constructor(baseUrl = 'http://localhost:8000') {
        this.baseUrl = baseUrl;
    }
    
    async analyze(data, query, llmConfig = {}) {
        const response = await fetch(`${this.baseUrl}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                data: data,
                query: query,
                llm_config: llmConfig
            })
        });
        
        return await response.json();
    }
    
    handleResult(response) {
        if (!response.success) {
            throw new Error(response.error);
        }
        
        const result = response.result;
        
        switch (result.type) {
            case 'chart':
                return this.handleChart(result);
            case 'dataframe':
                return this.handleDataFrame(result);
            case 'numeric':
                return this.handleNumeric(result);
            case 'text':
                return this.handleText(result);
            default:
                return result;
        }
    }
    
    handleChart(result) {
        // 创建图片元素
        const img = document.createElement('img');
        img.src = result.data;
        img.alt = result.query;
        return img;
    }
    
    handleDataFrame(result) {
        // 创建表格
        const table = document.createElement('table');
        const { columns, values } = result.data;
        
        // 表头
        const thead = table.createTHead();
        const headerRow = thead.insertRow();
        columns.forEach(col => {
            const th = document.createElement('th');
            th.textContent = col;
            headerRow.appendChild(th);
        });
        
        // 数据行
        const tbody = table.createTBody();
        values.forEach(row => {
            const tr = tbody.insertRow();
            row.forEach(cell => {
                const td = tr.insertCell();
                td.textContent = cell;
            });
        });
        
        return table;
    }
    
    handleNumeric(result) {
        const span = document.createElement('span');
        span.className = 'numeric-result';
        span.textContent = result.data.toLocaleString();
        return span;
    }
    
    handleText(result) {
        const div = document.createElement('div');
        div.className = 'text-result';
        div.innerHTML = result.data.replace(/\n/g, '<br>');
        return div;
    }
}

// 使用示例
const client = new PandasAIClient();

client.analyze([{
    "产品": ["笔记本", "鼠标", "键盘"],
    "销量": [100, 200, 150]
}], "创建产品销量柱状图")
.then(response => {
    const element = client.handleResult(response);
    document.body.appendChild(element);
})
.catch(error => {
    console.error('分析失败:', error);
});
```

## 最佳实践

### 1. 错误处理

```javascript
try {
    const response = await client.analyze(data, query);
    
    if (!response.success) {
        // 处理业务错误
        showError(response.error);
        return;
    }
    
    const result = client.handleResult(response);
    displayResult(result);
    
} catch (error) {
    // 处理网络错误
    showError('网络请求失败');
}
```

### 2. 类型检查

```javascript
function displayResult(response) {
    const result = response.result;
    
    switch (result.type) {
        case 'chart':
            displayChart(result.data);
            break;
        case 'dataframe':
            displayTable(result.data);
            break;
        case 'numeric':
            displayNumber(result.data);
            break;
        case 'text':
            displayText(result.data);
            break;
        case 'error':
            displayError(result.data);
            break;
        default:
            console.warn('未知结果类型:', result.type);
    }
}
```

### 3. 图表缓存

```javascript
const chartCache = new Map();

function handleChart(result) {
    const cacheKey = btoa(result.query); // 使用查询作为缓存键
    
    if (chartCache.has(cacheKey)) {
        return chartCache.get(cacheKey);
    }
    
    const img = document.createElement('img');
    img.src = result.data;
    img.onload = () => chartCache.set(cacheKey, img.cloneNode());
    
    return img;
}
```

## 迁移指南

### 从旧版本升级

**旧版本 (返回字符串)：**
```javascript
// 旧版本处理
const response = await fetch('/analyze', {
    method: 'POST',
    body: JSON.stringify({data, query})
});
const result = await response.json();
document.getElementById('result').textContent = result.result; // 直接字符串
```

**新版本 (结构化结果)：**
```javascript
// 新版本处理
const response = await fetch('/analyze', {
    method: 'POST',
    body: JSON.stringify({data, query})
});
const result = await response.json();

// 根据类型处理
if (result.result.type === 'text') {
    document.getElementById('result').textContent = result.result.data;
} else if (result.result.type === 'chart') {
    document.getElementById('result').innerHTML = 
        `<img src="${result.result.data}" alt="图表">`;
}
```

这个新的结构化处理方式让客户端能够更好地处理不同类型的分析结果，特别是图表类型的自动 base64 转换功能大大简化了图片处理流程。