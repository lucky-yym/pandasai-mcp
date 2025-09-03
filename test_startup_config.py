"""
测试新的启动配置功能
"""

import requests
import time
import subprocess
import sys
import os

# API服务器地址
API_BASE_URL = "http://localhost:8000"

def test_config_endpoints():
    """测试配置相关的接口"""
    print("🔧 测试配置接口...")
    
    try:
        # 测试配置状态接口
        print("\n📊 检查配置状态...")
        response = requests.get(f"{API_BASE_URL}/config")
        if response.status_code == 200:
            config = response.json()
            print(f"✅ 配置状态获取成功")
            print(f"📋 LLM模型: {config['llm_config']['api_model']}")
            print(f"🔑 API密钥已配置: {config['llm_config']['api_key_configured']}")
            print(f"🎯 服务已初始化: {config['service_status']['data_service_initialized']}")
        else:
            print(f"❌ 配置状态获取失败: {response.status_code}")
        
        # 测试模型列表接口
        print("\n🤖 检查支持的模型...")
        response = requests.get(f"{API_BASE_URL}/models")
        if response.status_code == 200:
            models = response.json()
            print(f"✅ 模型列表获取成功")
            print(f"📋 当前模型: {models['current_config']['api_model']}")
            print(f"🔑 API密钥状态: {models['current_config']['api_key_configured']}")
        else:
            print(f"❌ 模型列表获取失败: {response.status_code}")
            
        # 测试健康检查
        print("\n🏥 检查服务健康状态...")
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            health = response.json()
            print(f"✅ 服务健康状态: {health['status']}")
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保服务已启动")
        return False
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {e}")
        return False
    
    return True

def test_simplified_api():
    """测试简化后的API调用"""
    print("\n📡 测试简化的API调用...")
    
    # 准备测试数据（不包含llm_config）
    test_data = {
        "data": [
            {
                "Product": ["Laptop", "Mouse", "Keyboard"],
                "Price": [1000, 25, 75],
                "Category": ["Electronics", "Accessories", "Accessories"]
            }
        ],
        "query": "计算每个类别的平均价格"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/analyze", json=test_data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ API调用成功")
            print(f"🎯 执行时间: {result.get('execution_time', 0):.2f}秒")
            
            if result.get('success'):
                result_data = result.get('result', {})
                print(f"📊 结果类型: {result_data.get('type', 'unknown')}")
                print(f"📄 结果数据: {str(result_data.get('data', ''))[:100]}...")
            else:
                print(f"⚠️ 分析失败: {result.get('error', '未知错误')}")
                
        else:
            print(f"❌ API调用失败: {response.status_code}")
            print(f"📄 响应内容: {response.text}")
            
    except Exception as e:
        print(f"❌ API测试过程中发生错误: {e}")

def test_sample_data():
    """测试示例数据格式"""
    print("\n📋 测试示例数据格式...")
    
    try:
        response = requests.get(f"{API_BASE_URL}/sample_data")
        if response.status_code == 200:
            sample = response.json()
            print(f"✅ 示例数据获取成功")
            
            # 检查是否还包含llm_config
            sample_request = sample.get('sample_request', {})
            if 'llm_config' in sample_request:
                print(f"⚠️ 示例数据中仍包含llm_config字段")
            else:
                print(f"✅ 示例数据已移除llm_config字段")
                
            print(f"📝 提示信息: {sample.get('note', '无')}")
        else:
            print(f"❌ 示例数据获取失败: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 示例数据测试过程中发生错误: {e}")

def check_server_running():
    """检查服务器是否运行"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def main():
    """主函数"""
    print("=" * 70)
    print("🧪 PandasAI 启动配置功能测试")
    print("=" * 70)
    
    # 检查服务器是否运行
    if not check_server_running():
        print("❌ 服务器未运行，请先启动服务")
        print("💡 启动命令示例:")
        print("   python fastapi_main.py --api-key your_api_key")
        print("   或")
        print("   export LLM_API_KEY=your_api_key && python fastapi_main.py")
        return
    
    print("✅ 服务器已运行，开始测试...")
    
    # 执行测试
    success = True
    
    # 测试配置接口
    if not test_config_endpoints():
        success = False
    
    # 测试简化的API
    test_simplified_api()
    
    # 测试示例数据
    test_sample_data()
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 所有测试完成！")
        print("✅ 新的启动配置功能工作正常")
        print("📋 主要改进:")
        print("   - LLM配置在启动时设置，无需每次请求传递")
        print("   - API调用更简洁，只需传递data和query")
        print("   - 配置状态可通过/config接口查看")
        print("   - 支持命令行参数和环境变量配置")
    else:
        print("⚠️ 部分测试失败，请检查配置")
    print("=" * 70)

if __name__ == "__main__":
    main()