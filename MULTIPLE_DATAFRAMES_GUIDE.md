# 多DataFrame分析功能使用指南

## 功能概述

本项目现已支持使用多个DataFrame进行数据分析，您可以同时传入多个相关的数据集，让PandasAI帮助您进行跨数据集的分析和查询。

## API接口

### 接口地址
```
POST /analyze
```

### 请求格式

```json
{
  "data": [
    {
      "EmployeeID": [1, 2, 3, 4, 5],
      "Name": ["John", "Emma", "Liam", "Olivia", "William"],
      "Department": ["HR", "Sales", "IT", "Marketing", "Finance"]
    },
    {
      "EmployeeID": [1, 2, 3, 4, 5],
      "Salary": [5000, 6000, 4500, 7000, 5500]
    }
  ],
  "query": "谁的工资最高？"
}
```

> **注意**：LLM配置现已通过启动参数设置，无需在每个请求中传递。

### 参数说明

- **data**: 数据列表，每个元素是一个DataFrame的字典表示
  - 每个DataFrame格式为 `{列名: [值列表]}`
  - 所有DataFrame中的列数据长度必须一致
  - 支持传入2个或更多相关的数据集

- **query**: 您想要询问的问题或分析指令
  - 可以是跨数据集的查询，如"哪个部门的平均工资最高？"
  - 支持中文和英文查询
  - 支持图表生成请求，如"生成销售对比图表"

### 服务配置

LLM配置现已通过启动参数设置：

```bash
# 启动服务时配置
python fastapi_main.py --api-key your_api_key --api-model qwen3-30b-a3b-instruct-2507

# 或通过环境变量
export LLM_API_KEY=your_api_key
export LLM_API_MODEL=qwen3-30b-a3b-instruct-2507
python fastapi_main.py
```

### 响应格式

响应现已支持智能结果类型处理：

```json
{
  "success": true,
  "result": {
    "type": "text",
    "data": "根据分析，Olivia的工资最高，为7000。",
    "query": "谁的工资最高？"
  },
  "execution_time": 2.45,
  "timestamp": "2025-09-03T10:30:45.123456"
}
```

如果生成图表，会返回base64格式：

```json
{
  "success": true,
  "result": {
    "type": "chart",
    "data": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
    "query": "生成工资对比图表"
  },
  "execution_time": 3.21,
  "timestamp": "2025-09-03T10:30:45.123456"
}
```

## 使用示例

### 1. 员工薪资分析

```python
import requests

data = {
    "data": [
        {
            "EmployeeID": [1, 2, 3, 4, 5],
            "Name": ["John", "Emma", "Liam", "Olivia", "William"],
            "Department": ["HR", "Sales", "IT", "Marketing", "Finance"]
        },
        {
            "EmployeeID": [1, 2, 3, 4, 5],
            "Salary": [5000, 6000, 4500, 7000, 5500]
        }
    ],
    "query": "哪个部门的员工工资最高？"
}

response = requests.post("http://localhost:8000/analyze", json=data)
result = response.json()
print(result["result"])
```

### 2. 销售数据分析

```python
data = {
    "data": [
        {
            "ProductID": [1, 2, 3, 4],
            "ProductName": ["Laptop", "Mouse", "Keyboard", "Monitor"],
            "Category": ["Electronics", "Accessories", "Accessories", "Electronics"]
        },
        {
            "ProductID": [1, 2, 3, 4],
            "Sales": [50000, 1200, 800, 25000],
            "Quantity": [100, 400, 200, 50]
        }
    ],
    "query": "哪个产品类别的销售额最高？"
}
```

### 3. 学生成绩分析

```python
data = {
    "data": [
        {
            "StudentID": [1, 2, 3, 4, 5],
            "Name": ["Alice", "Bob", "Charlie", "Diana", "Eve"],
            "Class": ["A", "B", "A", "C", "B"]
        },
        {
            "StudentID": [1, 2, 3, 4, 5],
            "Math": [95, 87, 92, 78, 85],
            "English": [88, 92, 85, 90, 87]
        }
    ],
    "query": "哪个班级的数学平均分最高？"
}
```

## 技术实现

本功能基于PandasAI的多DataFrame支持，使用以下方式实现：

```python
import pandasai as pai

# 创建多个DataFrame
employees_df = pai.DataFrame(employees_data)
salaries_df = pai.DataFrame(salaries_data)

# 使用pai.chat进行跨DataFrame查询
result = pai.chat("Who gets paid the most?", employees_df, salaries_df)
```

## 注意事项

1. **数据关联**: 确保多个DataFrame之间有逻辑关联（如共同的ID列）
2. **数据一致性**: 每个DataFrame内部的列数据长度必须一致
3. **API配置**: 需要在服务启动时正确配置LLM API密钥才能使用AI分析功能
4. **查询语言**: 支持中文和英文查询，建议使用清晰明确的问题描述
5. **性能考虑**: 多DataFrame分析可能需要更多时间，建议合理设置超时时间

## 错误处理

如果分析失败，系统会提供基础的统计信息作为降级处理：

```json
{
  "success": true,
  "result": "多个DataFrame数据分析结果（查询：谁的工资最高？）\n============================================================\n\n数据集 1:\n------------------------------\n数据形状：(5, 3)\n列名：['EmployeeID', 'Name', 'Department']\n...",
  "execution_time": 1.23,
  "timestamp": "2025-09-03T10:30:45.123456"
}
```

## 获取示例数据

您可以通过以下接口获取示例数据格式：

```
GET /sample_data
```

这将返回完整的请求示例，帮助您快速开始使用多DataFrame分析功能。