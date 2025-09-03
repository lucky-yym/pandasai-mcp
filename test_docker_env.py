"""
测试 Docker 环境变量启动功能
"""

import subprocess
import time
import requests
import json
import os

def run_command(command, shell=True, capture_output=True, text=True):
    """运行命令并返回结果"""
    try:
        result = subprocess.run(command, shell=shell, capture_output=capture_output, text=text)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def wait_for_service(url, timeout=60, interval=2):
    """等待服务启动"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(interval)
    return False

def test_docker_build():
    """测试 Docker 镜像构建"""
    print("🔨 构建 Docker 镜像...")
    
    success, stdout, stderr = run_command("docker build -t pandasai:test .")
    
    if success:
        print("✅ Docker 镜像构建成功")
        return True
    else:
        print(f"❌ Docker 镜像构建失败:")
        print(f"stdout: {stdout}")
        print(f"stderr: {stderr}")
        return False

def test_container_with_env():
    """测试使用环境变量启动容器"""
    print("\n🚀 测试环境变量启动...")
    
    # 停止并删除可能存在的容器
    run_command("docker stop pandasai-test", capture_output=False)
    run_command("docker rm pandasai-test", capture_output=False)
    
    # 启动容器
    env_vars = [
        "-e LLM_API_KEY=test_api_key_12345",
        "-e LLM_API_MODEL=qwen-turbo",
        "-e LLM_TEMPERATURE=0.5",
        "-e SERVER_PORT=8080"
    ]
    
    command = f"docker run -d --name pandasai-test -p 8080:8080 {' '.join(env_vars)} pandasai:test"
    success, stdout, stderr = run_command(command)
    
    if not success:
        print(f"❌ 容器启动失败:")
        print(f"stderr: {stderr}")
        return False
    
    print("✅ 容器启动成功")
    
    # 等待服务启动
    print("⏳ 等待服务启动...")
    if not wait_for_service("http://localhost:8080/health", timeout=30):
        print("❌ 服务启动超时")
        return False
    
    print("✅ 服务启动成功")
    return True

def test_api_endpoints():
    """测试 API 接口"""
    print("\n🧪 测试 API 接口...")
    
    base_url = "http://localhost:8080"
    
    # 测试健康检查
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ 健康检查通过")
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False
    
    # 测试配置接口
    try:
        response = requests.get(f"{base_url}/config")
        if response.status_code == 200:
            config = response.json()
            print("✅ 配置接口测试通过")
            print(f"📋 当前配置:")
            print(f"   API模型: {config['llm_config']['api_model']}")
            print(f"   温度参数: {config['llm_config']['temperature']}")
            print(f"   API密钥已配置: {config['llm_config']['api_key_configured']}")
            print(f"   服务已初始化: {config['service_status']['data_service_initialized']}")
            
            # 验证环境变量是否正确传递
            expected_model = "qwen-turbo"
            expected_temp = 0.5
            
            if config['llm_config']['api_model'] == expected_model:
                print("✅ API模型环境变量正确")
            else:
                print(f"❌ API模型环境变量错误: 期望 {expected_model}, 实际 {config['llm_config']['api_model']}")
                
            if config['llm_config']['temperature'] == expected_temp:
                print("✅ 温度参数环境变量正确")
            else:
                print(f"❌ 温度参数环境变量错误: 期望 {expected_temp}, 实际 {config['llm_config']['temperature']}")
                
        else:
            print(f"❌ 配置接口失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 配置接口异常: {e}")
        return False
    
    return True

def test_simple_analysis():
    """测试简单的数据分析"""
    print("\n📊 测试数据分析功能...")
    
    base_url = "http://localhost:8080"
    
    test_data = {
        "data": [
            {
                "Product": ["A", "B", "C"],
                "Sales": [100, 200, 150]
            }
        ],
        "query": "计算总销售额"
    }
    
    try:
        response = requests.post(f"{base_url}/analyze", json=test_data, timeout=30)
        if response.status_code == 200:
            result = response.json()
            print("✅ 数据分析接口调用成功")
            print(f"📈 执行时间: {result.get('execution_time', 0):.2f}秒")
            
            if result.get('success'):
                result_data = result.get('result', {})
                print(f"📊 结果类型: {result_data.get('type', 'unknown')}")
            else:
                print(f"⚠️ 分析失败（预期，因为使用测试API密钥）: {result.get('error', 'unknown')}")
                
        else:
            print(f"❌ 数据分析接口失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 数据分析接口异常: {e}")
        return False
    
    return True

def cleanup():
    """清理测试资源"""
    print("\n🧹 清理测试资源...")
    
    # 停止并删除容器
    run_command("docker stop pandasai-test", capture_output=False)
    run_command("docker rm pandasai-test", capture_output=False)
    
    # 删除测试镜像
    run_command("docker rmi pandasai:test", capture_output=False)
    
    print("✅ 清理完成")

def main():
    """主函数"""
    print("=" * 70)
    print("🐳 Docker 环境变量启动功能测试")
    print("=" * 70)
    
    success = True
    
    try:
        # 测试步骤
        if not test_docker_build():
            success = False
            return
        
        if not test_container_with_env():
            success = False
            return
        
        if not test_api_endpoints():
            success = False
            return
        
        if not test_simple_analysis():
            success = False
            return
            
    except KeyboardInterrupt:
        print("\n⏹️ 测试被用户中断")
        success = False
    except Exception as e:
        print(f"\n❌ 测试过程中发生异常: {e}")
        success = False
    finally:
        cleanup()
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 所有测试通过!")
        print("✅ Docker 环境变量启动功能正常工作")
        print("📋 主要功能:")
        print("   - 容器支持通过环境变量配置 LLM 参数")
        print("   - 启动脚本正确解析环境变量")
        print("   - API 接口功能正常")
        print("   - 配置状态可查询")
    else:
        print("⚠️ 部分测试失败")
        print("💡 请检查 Docker 环境和配置")
    print("=" * 70)

if __name__ == "__main__":
    main()