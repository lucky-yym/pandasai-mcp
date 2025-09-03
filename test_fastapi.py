"""
FastAPI接口测试脚本
"""

import requests
import json
import time

# 测试配置
BASE_URL = "http://localhost:8000"
TEST_API_KEY = "sk-2c7b61318fa545eabda9e067f2420d3e"  # 使用您的API Key

def test_health():
    """测试健康检查接口"""
    print("=== 测试健康检查接口 ===")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"请求失败: {response.text}")
            return False
    except Exception as e:
        print(f"请求异常: {str(e)}")
        return False

def test_models():
    """测试获取模型列表接口"""
    print("\n=== 测试获取模型列表接口 ===")
    try:
        response = requests.get(f"{BASE_URL}/models")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"支持的模型: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"请求失败: {response.text}")
            return False
    except Exception as e:
        print(f"请求异常: {str(e)}")
        return False

def test_sample_data():
    """测试获取示例数据接口"""
    print("\n=== 测试获取示例数据接口 ===")
    try:
        response = requests.get(f"{BASE_URL}/sample_data")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"示例数据: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"请求失败: {response.text}")
            return False
    except Exception as e:
        print(f"请求异常: {str(e)}")
        return False

def test_analyze():
    """测试数据分析接口"""
    print("\n=== 测试数据分析接口 ===")
    
    # 测试数据
    test_request = {
        "data": {
            "country": ["United States", "United Kingdom", "France", "Germany", "Italy"],
            "revenue": [5000, 3200, 2900, 4100, 2300]
        },
        "query": "分析各国的收入情况，并给出总结",
        "llm_config": {
            "api_key": TEST_API_KEY,
            "api_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            "api_model": "qwen3-30b-a3b-instruct-2507",
            "temperature": 0.7
        }
    }
    
    try:
        print("发送分析请求...")
        print(f"请求数据: {json.dumps(test_request, indent=2, ensure_ascii=False)}")
        
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/analyze",
            json=test_request,
            timeout=60
        )
        end_time = time.time()
        
        print(f"状态码: {response.status_code}")
        print(f"请求耗时: {end_time - start_time:.2f}秒")
        
        if response.status_code == 200:
            result = response.json()
            print(f"分析结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"请求失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"请求异常: {str(e)}")
        return False

def test_analyze_without_api_key():
    """测试不使用API Key的分析接口（应该使用模拟LLM）"""
    print("\n=== 测试模拟LLM分析接口 ===")
    
    test_request = {
        "data": {
            "product": ["产品A", "产品B", "产品C"],
            "sales": [100, 200, 150]
        },
        "query": "分析产品销售情况"
    }
    
    try:
        print("发送模拟分析请求...")
        response = requests.post(
            f"{BASE_URL}/analyze",
            json=test_request,
            timeout=30
        )
        
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"模拟分析结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return True
        else:
            print(f"请求失败: {response.text}")
            return False
            
    except Exception as e:
        print(f"请求异常: {str(e)}")
        return False

def test_invalid_data():
    """测试无效数据"""
    print("\n=== 测试无效数据处理 ===")
    
    # 测试空数据
    test_request = {
        "data": {},
        "query": "分析数据"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/analyze", json=test_request)
        print(f"空数据测试 - 状态码: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        # 测试不一致的数据长度
        test_request2 = {
            "data": {
                "col1": [1, 2, 3],
                "col2": [1, 2]  # 长度不一致
            },
            "query": "分析数据"
        }
        
        response2 = requests.post(f"{BASE_URL}/analyze", json=test_request2)
        print(f"不一致长度测试 - 状态码: {response2.status_code}")
        if response2.status_code == 200:
            result2 = response2.json()
            print(f"响应: {json.dumps(result2, indent=2, ensure_ascii=False)}")
        
        return True
        
    except Exception as e:
        print(f"测试异常: {str(e)}")
        return False

def run_all_tests():
    """运行所有测试"""
    print("开始FastAPI接口测试")
    print("请确保FastAPI服务正在运行在 http://localhost:8000")
    print("启动命令: python fastapi_main.py")
    print("=" * 60)
    
    tests = [
        ("健康检查", test_health),
        ("模型列表", test_models),
        ("示例数据", test_sample_data),
        ("模拟LLM分析", test_analyze_without_api_key),
        ("真实LLM分析", test_analyze),
        ("无效数据处理", test_invalid_data)
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"{test_name} 测试异常: {str(e)}")
            results[test_name] = False
        
        time.sleep(1)  # 等待1秒再进行下一个测试
    
    # 总结
    print("\n" + "=" * 60)
    print("测试结果总结:")
    for test_name, success in results.items():
        status = "✅ 通过" if success else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    passed = sum(results.values())
    total = len(results)
    print(f"\n总计: {passed}/{total} 个测试通过")

if __name__ == "__main__":
    run_all_tests()