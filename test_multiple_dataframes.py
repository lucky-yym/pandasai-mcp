"""
测试多DataFrame功能的示例脚本
"""

import requests
import json

# API服务器地址
API_BASE_URL = "http://localhost:8000"

def test_multiple_dataframes():
    """测试多DataFrame分析功能"""
    
    # 准备测试数据（参考您提供的示例）
    test_data = {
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
        "query": "谁的工资最高？",
        "llm_config": {
            "api_key": "your_api_key_here",  # 这里需要您的实际API密钥
            "api_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            "api_model": "qwen3-30b-a3b-instruct-2507",
            "temperature": 0.7
        }
    }
    
    try:
        print("🚀 开始测试多DataFrame分析功能...")
        print(f"📊 发送数据：")
        print(f"   - 数据集1: 员工信息 ({len(test_data['data'][0]['EmployeeID'])} 行)")
        print(f"   - 数据集2: 薪资信息 ({len(test_data['data'][1]['EmployeeID'])} 行)")
        print(f"   - 查询问题: {test_data['query']}")
        
        # 发送请求到API
        response = requests.post(
            f"{API_BASE_URL}/analyze",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        # 处理响应
        if response.status_code == 200:
            result = response.json()
            print("✅ 请求成功!")
            print(f"📈 分析结果:")
            print(f"   - 成功: {result.get('success')}")
            print(f"   - 执行时间: {result.get('execution_time', 0):.2f}秒")
            print(f"   - 结果: {result.get('result', '无结果')}")
            
            if result.get('error'):
                print(f"⚠️  错误信息: {result['error']}")
                
        else:
            print(f"❌ 请求失败，状态码: {response.status_code}")
            print(f"📄 响应内容: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到API服务器，请确保服务器已启动")
        print("💡 启动服务器命令: python fastapi_main.py")
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")

def test_sample_data_api():
    """测试获取示例数据API"""
    try:
        print("\n🔍 获取示例数据格式...")
        response = requests.get(f"{API_BASE_URL}/sample_data")
        
        if response.status_code == 200:
            sample = response.json()
            print("✅ 成功获取示例数据:")
            print(json.dumps(sample, indent=2, ensure_ascii=False))
        else:
            print(f"❌ 获取示例数据失败，状态码: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 获取示例数据时发生错误: {str(e)}")

def test_health_check():
    """测试健康检查API"""
    try:
        print("\n🏥 检查服务健康状态...")
        response = requests.get(f"{API_BASE_URL}/health")
        
        if response.status_code == 200:
            health = response.json()
            print(f"✅ 服务状态: {health.get('status')}")
            print(f"🕒 检查时间: {health.get('timestamp')}")
        else:
            print(f"❌ 健康检查失败，状态码: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 健康检查时发生错误: {str(e)}")

def main():
    """主函数"""
    print("=" * 60)
    print("📊 PandasAI 多DataFrame功能测试")
    print("=" * 60)
    
    # 1. 健康检查
    test_health_check()
    
    # 2. 获取示例数据
    test_sample_data_api()
    
    # 3. 测试多DataFrame分析
    test_multiple_dataframes()
    
    print("\n" + "=" * 60)
    print("🎯 测试完成")
    print("=" * 60)

if __name__ == "__main__":
    main()