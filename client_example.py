"""
客户端示例：如何处理不同类型的分析结果
"""

import requests
import base64
import json
from pathlib import Path
from typing import Dict, Any

class PandasAIClient:
    """PandasAI 客户端类"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
    
    def analyze(self, data: list, query: str, llm_config: dict = None) -> Dict[str, Any]:
        """
        发送分析请求
        
        Args:
            data: 数据列表，每个元素为一个DataFrame字典
            query: 查询问题
            llm_config: LLM配置
            
        Returns:
            Dict: 分析结果
        """
        try:
            payload = {
                "data": data,
                "query": query,
                "llm_config": llm_config or {}
            }
            
            response = requests.post(f"{self.base_url}/analyze", json=payload)
            response.raise_for_status()
            
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"请求失败: {str(e)}",
                "result": None
            }
    
    def process_result(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理API响应结果
        
        Args:
            response: API响应
            
        Returns:
            Dict: 处理后的结果
        """
        if not response.get('success'):
            return {
                "type": "error",
                "message": response.get('error', '未知错误'),
                "data": None
            }
        
        result = response.get('result', {})
        result_type = result.get('type', 'unknown')
        
        # 根据结果类型进行不同处理
        if result_type == 'chart':
            return self._handle_chart_result(result)
        elif result_type == 'dataframe':
            return self._handle_dataframe_result(result)
        elif result_type == 'numeric':
            return self._handle_numeric_result(result)
        elif result_type == 'text':
            return self._handle_text_result(result)
        elif result_type == 'error':
            return self._handle_error_result(result)
        else:
            return {
                "type": "unknown",
                "message": f"未知结果类型: {result_type}",
                "data": result.get('data')
            }
    
    def _handle_chart_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """处理图表结果"""
        base64_data = result.get('data', '')
        
        if base64_data.startswith('data:image'):
            # 提取base64数据
            _, base64_content = base64_data.split(',', 1)
            
            return {
                "type": "chart",
                "message": "图表生成成功",
                "data": {
                    "base64": base64_content,
                    "full_data_url": base64_data,
                    "original_path": result.get('original_path'),
                    "format": self._get_image_format(base64_data)
                }
            }
        else:
            return {
                "type": "error",
                "message": "图表数据格式无效",
                "data": None
            }
    
    def _handle_dataframe_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """处理数据框结果"""
        data = result.get('data', {})
        
        return {
            "type": "dataframe",
            "message": "数据框结果",
            "data": {
                "columns": data.get('columns', []),
                "values": data.get('values', []),
                "index": data.get('index', []),
                "dtypes": data.get('dtypes', {}),
                "shape": (len(data.get('values', [])), len(data.get('columns', [])))
            }
        }
    
    def _handle_numeric_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """处理数值结果"""
        return {
            "type": "numeric",
            "message": "数值计算结果",
            "data": {
                "value": result.get('data'),
                "formatted": self._format_number(result.get('data'))
            }
        }
    
    def _handle_text_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """处理文本结果"""
        return {
            "type": "text",
            "message": "文本分析结果",
            "data": {
                "content": result.get('data', ''),
                "length": len(str(result.get('data', '')))
            }
        }
    
    def _handle_error_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """处理错误结果"""
        return {
            "type": "error",
            "message": "分析过程中发生错误",
            "data": {
                "error": result.get('data', ''),
                "fallback": result.get('fallback')
            }
        }
    
    def _get_image_format(self, data_url: str) -> str:
        """从data URL中提取图片格式"""
        if 'image/png' in data_url:
            return 'png'
        elif 'image/jpeg' in data_url:
            return 'jpeg'
        elif 'image/svg' in data_url:
            return 'svg'
        else:
            return 'unknown'
    
    def _format_number(self, value) -> str:
        """格式化数字显示"""
        if isinstance(value, (int, float)):
            if isinstance(value, float) and value.is_integer():
                return str(int(value))
            elif isinstance(value, float):
                return f"{value:.2f}"
            else:
                return str(value)
        return str(value)
    
    def save_chart(self, chart_data: Dict[str, Any], filename: str = None) -> str:
        """
        保存图表到文件
        
        Args:
            chart_data: 图表数据字典
            filename: 保存的文件名
            
        Returns:
            str: 保存的文件路径
        """
        if chart_data.get('format') == 'unknown':
            raise ValueError("无效的图表格式")
        
        # 生成文件名
        if not filename:
            filename = f"chart.{chart_data.get('format', 'png')}"
        
        # 确保文件扩展名正确
        if not filename.endswith(f".{chart_data.get('format')}"):
            filename += f".{chart_data.get('format')}"
        
        # 解码并保存
        base64_content = chart_data.get('base64', '')
        image_data = base64.b64decode(base64_content)
        
        with open(filename, 'wb') as f:
            f.write(image_data)
        
        return filename

# 使用示例
def demo_usage():
    """演示客户端使用方法"""
    print("🚀 PandasAI 客户端使用示例")
    print("=" * 50)
    
    # 创建客户端
    client = PandasAIClient()
    
    # 准备测试数据
    test_data = [
        {
            "部门": ["销售", "研发", "市场", "人事"],
            "人数": [15, 25, 8, 5],
            "预算": [500000, 800000, 200000, 150000]
        }
    ]
    
    # 测试不同类型的查询
    queries = [
        "各部门的人数总和是多少？",  # 数值结果
        "创建一个部门人数的柱状图",      # 图表结果
        "按预算降序排列各部门",         # 数据框结果
        "分析各部门的人员配置情况"      # 文本结果
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n📊 测试 {i}: {query}")
        print("-" * 40)
        
        # 发送请求
        response = client.analyze(test_data, query)
        
        # 处理结果
        processed = client.process_result(response)
        
        print(f"✅ 结果类型: {processed['type']}")
        print(f"📝 消息: {processed['message']}")
        
        # 根据类型显示不同信息
        if processed['type'] == 'chart':
            chart_data = processed['data']
            print(f"🖼️  图表格式: {chart_data['format']}")
            print(f"📏 Base64长度: {len(chart_data['base64'])} 字符")
            
            # 保存图表
            try:
                filename = client.save_chart(chart_data, f"demo_chart_{i}.{chart_data['format']}")
                print(f"💾 图表已保存: {filename}")
            except Exception as e:
                print(f"❌ 保存失败: {e}")
        
        elif processed['type'] == 'dataframe':
            df_data = processed['data']
            print(f"📊 数据维度: {df_data['shape']}")
            print(f"📋 列名: {df_data['columns']}")
        
        elif processed['type'] == 'numeric':
            num_data = processed['data']
            print(f"🔢 数值: {num_data['value']}")
            print(f"🎨 格式化: {num_data['formatted']}")
        
        elif processed['type'] == 'text':
            text_data = processed['data']
            print(f"📄 内容长度: {text_data['length']} 字符")
            print(f"📖 内容预览: {text_data['content'][:100]}...")
        
        elif processed['type'] == 'error':
            error_data = processed['data']
            print(f"❌ 错误: {error_data['error']}")
            if error_data.get('fallback'):
                print(f"🔄 降级处理已提供")

if __name__ == "__main__":
    demo_usage()