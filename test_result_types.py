"""
测试新的结果类型处理功能
"""

import requests
import json

# API服务器地址
API_BASE_URL = "http://localhost:8000"

def test_text_result():
    """测试文本类型结果"""
    print("🔤 测试文本结果...")
    
    data = {
        "data": [
            {
                "Product": ["Laptop", "Mouse", "Keyboard"],
                "Price": [1000, 25, 75]
            }
        ],
        "query": "产品的平均价格是多少？"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/analyze", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 响应成功!")
            print(f"📝 结果类型: {result.get('result', {}).get('type', 'unknown')}")
            print(f"📊 结果数据: {result.get('result', {}).get('data', 'no data')}")
        else:
            print(f"❌ 请求失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")

def test_chart_result():
    """测试图表类型结果"""
    print("\n📊 测试图表结果...")
    
    data = {
        "data": [
            {
                "Month": ["Jan", "Feb", "Mar", "Apr"],
                "Sales": [100, 150, 200, 180]
            }
        ],
        "query": "创建一个销售趋势的折线图"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/analyze", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 响应成功!")
            
            result_data = result.get('result', {})
            result_type = result_data.get('type', 'unknown')
            print(f"📊 结果类型: {result_type}")
            
            if result_type == 'chart':
                chart_data = result_data.get('data', '')
                if chart_data.startswith('data:image'):
                    print(f"🖼️  图表已转换为base64，长度: {len(chart_data)} 字符")
                    print(f"🗑️  原始路径: {result_data.get('original_path', 'unknown')}")
                else:
                    print(f"📈 图表数据: {chart_data[:100]}...")
            else:
                print(f"📄 其他数据: {result_data.get('data', 'no data')}")
        else:
            print(f"❌ 请求失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")

def test_dataframe_result():
    """测试数据框类型结果"""
    print("\n📋 测试数据框结果...")
    
    data = {
        "data": [
            {
                "Employee": ["Alice", "Bob", "Charlie", "Diana"],
                "Department": ["IT", "Sales", "IT", "HR"],
                "Salary": [70000, 50000, 75000, 60000]
            }
        ],
        "query": "按部门分组，显示平均工资"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/analyze", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 响应成功!")
            
            result_data = result.get('result', {})
            result_type = result_data.get('type', 'unknown')
            print(f"📊 结果类型: {result_type}")
            
            if result_type == 'dataframe':
                df_data = result_data.get('data', {})
                print(f"📊 数据框列: {df_data.get('columns', [])}")
                print(f"📊 数据框行数: {len(df_data.get('values', []))}")
                print(f"📊 数据类型: {df_data.get('dtypes', {})}")
            else:
                print(f"📄 其他数据: {result_data.get('data', 'no data')}")
        else:
            print(f"❌ 请求失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")

def test_numeric_result():
    """测试数值类型结果"""
    print("\n🔢 测试数值结果...")
    
    data = {
        "data": [
            {
                "Value": [10, 20, 30, 40, 50]
            }
        ],
        "query": "计算所有值的总和"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/analyze", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 响应成功!")
            
            result_data = result.get('result', {})
            result_type = result_data.get('type', 'unknown')
            print(f"📊 结果类型: {result_type}")
            
            if result_type == 'numeric':
                numeric_value = result_data.get('data')
                print(f"🔢 数值结果: {numeric_value}")
                print(f"🔢 数值类型: {type(numeric_value).__name__}")
            else:
                print(f"📄 其他数据: {result_data.get('data', 'no data')}")
        else:
            print(f"❌ 请求失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")

def test_error_handling():
    """测试错误处理"""
    print("\n❌ 测试错误处理...")
    
    data = {
        "data": [
            {
                "Invalid": ["data", "format"]
            }
        ],
        "query": "这是一个可能失败的查询"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/analyze", json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"📡 响应状态: {result.get('success')}")
            
            if result.get('success'):
                result_data = result.get('result', {})
                print(f"📊 结果类型: {result_data.get('type', 'unknown')}")
            else:
                print(f"❌ 分析失败: {result.get('error', 'unknown error')}")
                
            # 检查是否有降级处理
            result_data = result.get('result', {})
            if result_data.get('type') == 'error' and 'fallback' in result_data:
                print(f"🔄 提供了降级处理结果")
        else:
            print(f"❌ HTTP请求失败: {response.status_code}")
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")

def main():
    """主函数"""
    print("=" * 70)
    print("🧪 PandasAI 结果类型处理测试")
    print("=" * 70)
    
    # 测试各种结果类型
    test_text_result()
    test_chart_result()
    test_dataframe_result()
    test_numeric_result()
    test_error_handling()
    
    print("\n" + "=" * 70)
    print("🎯 所有测试完成!")
    print("📋 客户端现在可以根据result.type字段处理不同类型的数据:")
    print("   - text: 文本结果，直接显示data字段")
    print("   - chart: 图表结果，data字段为base64图片")
    print("   - dataframe: 数据框结果，data字段包含结构化数据")
    print("   - numeric: 数值结果，data字段为数字")
    print("   - error: 错误结果，data字段为错误信息")
    print("=" * 70)

if __name__ == "__main__":
    main()