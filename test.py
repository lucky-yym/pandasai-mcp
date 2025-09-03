import pandasai as pai
import os
from pandasai.llm.base import LLM
from pandasai_litellm.litellm import LiteLLM
# from pandasai_openai.openai import OpenAI  # 注释掉这行，因为我们使用自定义LLM
import requests
import json

# 自定义阿里模型的LLM类
class AliLLM(LLM):
    def __init__(self, api_key, api_url,api_model,temperature=0.7):
        self.api_key = api_key
        self.api_url = api_url  # 阿里模型的API端点URL
        self.api_model = api_model
        self.temperature = temperature
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    @property
    def type(self):
        return "ali"  # 自定义类型标识

    def call(self, prompt, context=None, **kwargs) -> str:
        # 处理prompt参数 - 它可能是字符串或Prompt对象
        if hasattr(prompt, 'to_string'):
            # 如果是Prompt对象，调用其to_string方法
            prompt_text = prompt.to_string()
        elif hasattr(prompt, '__str__'):
            # 如果有__str__方法，使用str()转换
            prompt_text = str(prompt)
        else:
            # 否则直接使用
            prompt_text = prompt
            
        print(f"收到提示: {prompt_text[:100]}...")  # 调试信息
        
        # 构造符合阿里模型API要求的请求体
        payload = {
            "model": self.api_model,  # 阿里模型名称，根据实际情况修改
            "messages": [{"role": "user", "content": prompt_text}],
            "temperature": self.temperature
        }

        try:
            # 发送请求到阿里模型API
            print("正在向阿里云API发送请求...")
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )

            print(f"API响应状态码: {response.status_code}")
            
            # 处理响应
            if response.status_code == 200:
                result = response.json()
                print(f"API响应成功，内容长度: {len(str(result))}")
                # 根据阿里API的实际返回结构提取内容
                content = result["choices"][0]["message"]["content"]
                print(f"生成的代码: {content[:1000]}...")  # 显示前200个字符
                return content
            else:
                error_msg = f"阿里模型API请求失败: {response.status_code} - {response.text}"
                print(error_msg)
                raise Exception(error_msg)
                
        except requests.exceptions.RequestException as e:
            error_msg = f"网络请求异常: {str(e)}"
            print(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            error_msg = f"处理API响应时出错: {str(e)}"
            print(error_msg)
            raise Exception(error_msg)


if __name__ == "__main__":
    print("=== PandasAI 阿里云LLM测试 ===")
    
    # 配置阿里模型
    api_key = "sk-2c7b61318fa545eabda9e067f2420d3e"
    api_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"  # 例如通义千问的API地址
    api_model = "qwen3-30b-a3b-instruct-2507"  # 例如通义千问的模型名称

    
     # 实例化阿里LLM
    print("\n实例化阿里LLM...")
    llm = AliLLM(api_key=api_key, api_url=api_url, api_model=api_model)

    
    print("设置PandasAI配置...")
    pai.config.set({"llm": llm})
    
    #pai.api_key= "PAI-eec336ed-3c69-44d6-aaa8-13766f5bd107"
    #pai.api_key.set("PAI-eec336ed-3c69-44d6-aaa8-13766f5bd107")

    # Sample DataFrame
    print("\n创建示例DataFrame...")
    df = pai.DataFrame({
        "country": ["United States", "United Kingdom", "France", "Germany", "Italy", "Spain", "Canada", "Australia", "Japan", "China"],
        "revenue": [5000, 3200, 2900, 4100, 2300, 2100, 2500, 2600, 4500, 7000]
    })
    
    print("DataFrame创建成功:")
    print(df.head())

    print("\n开始执行查询...")
    result = pai.chat('那个国家最好?用中文回答',df)
    print("结果：")
    print(result.value)