from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi_mcp import FastApiMCP
from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
import pandas as pd
import json
import traceback
from datetime import datetime
import logging
import argparse
import os

# 配置中文字体支持
try:
    import font_config
    logger = logging.getLogger(__name__)
    logger.info("中文字体配置已加载")
except ImportError as e:
    logger = logging.getLogger(__name__)
    logger.warning(f"无法加载中文字体配置: {e}")

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 全局变量存储LLM配置和数据分析服务实例
GLOBAL_LLM_CONFIG = {}
GLOBAL_DATA_SERVICE = None

def parse_startup_args():
    """
    解析启动参数
    """
    parser = argparse.ArgumentParser(description='PandasAI FastAPI 服务')
    
    # LLM配置参数
    parser.add_argument('--api-key', type=str, help='LLM API密钥')
    parser.add_argument('--api-url', type=str, 
                       default='https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
                       help='LLM API地址')
    parser.add_argument('--api-model', type=str, 
                       default='qwen3-30b-a3b-instruct-2507',
                       help='LLM模型名称')
    parser.add_argument('--temperature', type=float, default=0.7, help='模型温度参数')
    
    # 服务器配置参数
    parser.add_argument('--host', type=str, default='0.0.0.0', help='服务器监听地址')
    parser.add_argument('--port', type=int, default=8000, help='服务器端口')
    
    # 环境变量支持
    args = parser.parse_args()
    
    # 从环境变量读取配置（优先级低于命令行参数）
    if not args.api_key:
        args.api_key = os.getenv('LLM_API_KEY')
    if not args.api_url:
        args.api_url = os.getenv('LLM_API_URL', args.api_url)
    if not args.api_model:
        args.api_model = os.getenv('LLM_API_MODEL', args.api_model)
    
    return args

def init_global_service(llm_config: Dict[str, Any]):
    """
    初始化全局数据分析服务
    """
    global GLOBAL_DATA_SERVICE, GLOBAL_LLM_CONFIG
    
    GLOBAL_LLM_CONFIG = llm_config
    
    try:
        from data_analysis_service import DataAnalysisService
        GLOBAL_DATA_SERVICE = DataAnalysisService(llm_config=llm_config)
        logger.info(f"全局数据分析服务初始化成功，使用模型: {llm_config.get('api_model', 'unknown')}")
    except Exception as e:
        logger.error(f"全局数据分析服务初始化失败: {str(e)}")
        GLOBAL_DATA_SERVICE = None

app = FastAPI(
    title="PandasAI MCP API",
    description="基于PandasAI和阿里云LLM的数据分析API服务",
    version="1.0.0"
)

# 数据模型定义
class DataFrameRequest(BaseModel):
    data: List[Dict[str, List[Any]]] = Field(..., description="多个DataFrame的JSON数据列表，每个元素格式为{列名: [值列表]}")
    query: str = Field(..., description="用户的查询问题或指令", min_length=1)

class DataFrameResponse(BaseModel):
    success: bool = Field(description="请求是否成功")
    result: Optional[Dict[str, Any]] = Field(None, description="分析结果，包含类型和数据")
    error: Optional[str] = Field(None, description="错误信息")
    execution_time: Optional[float] = Field(None, description="执行时间（秒）")
    timestamp: str = Field(description="响应时间戳")

class HealthResponse(BaseModel):
    status: str = Field(description="服务状态")
    timestamp: str = Field(description="检查时间")

# 健康检查接口
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查接口"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat()
    )

# 主要数据分析接口
@app.post("/analyze", operation_id="analyze",response_model=DataFrameResponse)
async def analyze_dataframe(request: DataFrameRequest):
    """
    数据分析接口
    
    接收DataFrame的JSON数据和查询内容，返回分析结果
    """
    start_time = datetime.now()
    
    try:
        logger.info(f"收到分析请求，查询内容: {request.query[:100]}...")
        
        # 检查全局服务是否初始化
        if GLOBAL_DATA_SERVICE is None:
            raise Exception("数据分析服务未初始化，请检查LLM配置")
        
        # 执行分析
        result = await GLOBAL_DATA_SERVICE.analyze_multiple(request.data, request.query)
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(f"分析完成，耗时: {execution_time:.2f}秒")
        
        return DataFrameResponse(
            success=True,
            result=result,
            execution_time=execution_time,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        execution_time = (datetime.now() - start_time).total_seconds()
        error_msg = f"分析失败: {str(e)}"
        logger.error(f"{error_msg}\n{traceback.format_exc()}")
        
        return DataFrameResponse(
            success=False,
            error=error_msg,
            execution_time=execution_time,
            timestamp=datetime.now().isoformat()
        )

# 异步分析接口（可选）
@app.post("/analyze_async", operation_id="analyze_async")
async def analyze_dataframe_async(request: DataFrameRequest, background_tasks: BackgroundTasks):
    """
    异步数据分析接口
    
    提交分析任务到后台执行，立即返回任务ID
    """
    task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
    
    # 这里可以添加任务队列逻辑
    # background_tasks.add_task(process_analysis_task, task_id, request)
    
    return {
        "task_id": task_id,
        "status": "submitted",
        "message": "分析任务已提交，请使用task_id查询结果"
    }

# 获取支持的模型列表
@app.get("/models")
async def get_supported_models():
    """获取支持的LLM模型列表"""
    return {
        "supported_models": [
            {
                "provider": "alibaba",
                "models": [
                    "qwen3-30b-a3b-instruct-2507",
                    "qwen-turbo",
                    "qwen-plus",
                    "qwen-max"
                ]
            }
        ],
        "current_config": {
            "api_url": GLOBAL_LLM_CONFIG.get('api_url', 'unknown'),
            "api_model": GLOBAL_LLM_CONFIG.get('api_model', 'unknown'),
            "temperature": GLOBAL_LLM_CONFIG.get('temperature', 0.7),
            "api_key_configured": bool(GLOBAL_LLM_CONFIG.get('api_key'))
        }
    }

# 示例数据接口
@app.get("/sample_data")
async def get_sample_data():
    """获取示例数据格式"""
    return {
        "sample_request": {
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
        },
        "note": "LLM配置已在启动时设置，无需在请求中传递"
    }

# 获取字体配置信息
@app.get("/font_info")
async def get_font_info():
    """获取当前中文字体配置信息"""
    try:
        import font_config
        font_info = font_config.get_chinese_font_info()
        
        # 测试生成中文图表
        import matplotlib.pyplot as plt
        import io
        import base64
        
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.text(0.5, 0.5, '中文字体测试\n图表显示正常', 
                ha='center', va='center', fontsize=16)
        ax.set_title('中文字体测试图表')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        # 保存图表为base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        plt.close(fig)
        
        return {
            "font_config": font_info,
            "status": "success",
            "message": "中文字体配置正常",
            "test_chart": f"data:image/png;base64,{image_base64}"
        }
        
    except Exception as e:
        return {
            "font_config": None,
            "status": "error",
            "message": f"字体配置错误: {str(e)}",
            "test_chart": None
        }

# 获取配置状态接口
@app.get("/config")
async def get_config_status():
    """获取当前LLM配置状态"""
    return {
        "llm_config": {
            "api_url": GLOBAL_LLM_CONFIG.get('api_url'),
            "api_model": GLOBAL_LLM_CONFIG.get('api_model'),
            "temperature": GLOBAL_LLM_CONFIG.get('temperature'),
            "api_key_configured": bool(GLOBAL_LLM_CONFIG.get('api_key')),
            "api_key_length": len(GLOBAL_LLM_CONFIG.get('api_key', '')) if GLOBAL_LLM_CONFIG.get('api_key') else 0
        },
        "service_status": {
            "data_service_initialized": GLOBAL_DATA_SERVICE is not None,
            "service_type": type(GLOBAL_DATA_SERVICE).__name__ if GLOBAL_DATA_SERVICE else None
        },
        "startup_time": datetime.now().isoformat()
    }



mcp = FastApiMCP(app)
mcp.mount_http()

def main():
    """主函数，解析参数并启动服务"""
    # 解析启动参数
    args = parse_startup_args()
    
    # 检查必需的API密钥
    if not args.api_key:
        logger.warning("未提供API密钥，服务将以限制模式运行")
        logger.info("请使用 --api-key 参数或设置 LLM_API_KEY 环境变量")
    
    # 准备LLM配置
    llm_config = {
        "api_key": args.api_key,
        "api_url": args.api_url,
        "api_model": args.api_model,
        "temperature": args.temperature
    }
    
    # 初始化全局服务
    init_global_service(llm_config)
    
    # 显示启动信息
    logger.info("=" * 60)
    logger.info("🚀 PandasAI FastAPI 服务启动")
    logger.info("=" * 60)
    logger.info(f"🔗 服务地址: http://{args.host}:{args.port}")
    logger.info(f"📊 API文档: http://{args.host}:{args.port}/docs")
    logger.info(f"🤖 LLM模型: {args.api_model}")
    logger.info(f"🔑 API密钥: {'*' * 8 if args.api_key else '未配置'}")
    logger.info(f"🌡️  温度参数: {args.temperature}")
    logger.info("=" * 60)
    
    # 启动FastAPI服务
    import uvicorn
    uvicorn.run(app, host=args.host, port=args.port)

if __name__ == "__main__":
    main()
   