"""
阿里云LLM模块
提供与阿里云大语言模型的集成功能
"""

from pandasai.llm.base import LLM
import requests
import json
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class AliLLM(LLM):
    """阿里云LLM实现类"""
    
    def __init__(self, 
                 api_key: str, 
                 api_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
                 api_model: str = "qwen3-30b-a3b-instruct-2507",
                 temperature: float = 0.7,
                 timeout: int = 30,
                 max_retries: int = 3):
        """
        初始化阿里云LLM
        
        Args:
            api_key: 阿里云API密钥
            api_url: API端点URL
            api_model: 模型名称
            temperature: 温度参数，控制生成文本的随机性
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
        """
        if not api_key:
            raise ValueError("API Key不能为空")
            
        self.api_key = api_key
        self.api_url = api_url
        self.api_model = api_model
        self.temperature = temperature
        self.timeout = timeout
        self.max_retries = max_retries
        
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    @property
    def type(self) -> str:
        """返回LLM类型标识"""
        return "alibaba_dashscope"

    def call(self, prompt, context: Optional[Dict] = None, **kwargs) -> str:
        """
        调用阿里云LLM生成响应
        
        Args:
            prompt: 输入提示，可以是字符串或Prompt对象
            context: 上下文信息（可选）
            **kwargs: 其他参数
            
        Returns:
            str: 生成的响应文本
            
        Raises:
            Exception: API调用失败时抛出异常
        """
        # 处理prompt参数
        prompt_text = self._extract_prompt_text(prompt)
        
        logger.info(f"收到提示 (长度: {len(prompt_text)}): {prompt_text[:100]}...")
        
        # 构造请求体
        payload = {
            "model": self.api_model,
            "messages": [{"role": "user", "content": prompt_text}],
            "temperature": self.temperature
        }
        
        # 添加其他参数
        if kwargs:
            payload.update(kwargs)
        
        # 重试机制
        for attempt in range(self.max_retries):
            try:
                logger.info(f"正在向阿里云API发送请求 (尝试 {attempt + 1}/{self.max_retries})...")
                
                response = requests.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload,
                    timeout=self.timeout
                )
                
                logger.info(f"API响应状态码: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    content = self._extract_response_content(result)
                    logger.info(f"生成成功，内容长度: {len(content)}")
                    logger.debug(f"生成的内容: {content[:200]}...")
                    return content
                else:
                    error_msg = f"API请求失败: {response.status_code} - {response.text}"
                    logger.warning(error_msg)
                    
                    if attempt == self.max_retries - 1:
                        raise Exception(error_msg)
                    
            except requests.exceptions.RequestException as e:
                error_msg = f"网络请求异常: {str(e)}"
                logger.warning(f"{error_msg} (尝试 {attempt + 1}/{self.max_retries})")
                
                if attempt == self.max_retries - 1:
                    raise Exception(error_msg)
                    
            except Exception as e:
                error_msg = f"处理API响应时出错: {str(e)}"
                logger.error(error_msg)
                
                if attempt == self.max_retries - 1:
                    raise Exception(error_msg)
        
        raise Exception("所有重试均失败")

    def _extract_prompt_text(self, prompt) -> str:
        """从prompt对象中提取文本内容"""
        if hasattr(prompt, 'to_string'):
            return prompt.to_string()
        elif hasattr(prompt, '__str__'):
            return str(prompt)
        else:
            return prompt

    def _extract_response_content(self, response_data: Dict) -> str:
        """从API响应中提取内容"""
        try:
            # 标准OpenAI格式
            if "choices" in response_data and len(response_data["choices"]) > 0:
                choice = response_data["choices"][0]
                if "message" in choice and "content" in choice["message"]:
                    return choice["message"]["content"]
                elif "text" in choice:
                    return choice["text"]
            
            # 阿里云特有格式
            if "output" in response_data and "text" in response_data["output"]:
                return response_data["output"]["text"]
            
            # 通用内容字段
            if "content" in response_data:
                return response_data["content"]
            
            # 如果找不到标准字段，返回整个响应的字符串形式
            logger.warning("未找到标准响应格式，返回完整响应")
            return json.dumps(response_data, ensure_ascii=False, indent=2)
            
        except Exception as e:
            logger.error(f"解析响应内容失败: {str(e)}")
            return f"解析响应失败: {str(e)}"

    def validate_config(self) -> bool:
        """验证配置是否有效"""
        try:
            # 发送简单测试请求
            test_payload = {
                "model": self.api_model,
                "messages": [{"role": "user", "content": "测试连接"}],
                "temperature": 0.1,
                "max_tokens": 10
            }
            
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=test_payload,
                timeout=10
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"配置验证失败: {str(e)}")
            return False

class MockAliLLM(LLM):
    """模拟阿里云LLM，用于测试和开发"""
    
    def __init__(self):
        self.api_model = "mock_model"
    
    @property
    def type(self) -> str:
        return "mock_alibaba"
    
    def call(self, prompt, context: Optional[Dict] = None, **kwargs) -> str:
        """返回模拟响应"""
        prompt_text = str(prompt) if hasattr(prompt, '__str__') else prompt
        
        # 根据提示内容返回不同的模拟响应
        if "分析" in prompt_text or "analysis" in prompt_text.lower():
            return """
# 数据分析结果

根据提供的数据，我进行了以下分析：

## 主要发现
- 数据中包含多个维度的信息
- 各项指标显示出明显的趋势
- 存在一些值得关注的异常值

## 建议
1. 进一步收集相关数据
2. 深入分析关键指标
3. 制定相应的优化策略

*注意：这是模拟响应，实际使用请配置真实的API Key*
"""
        else:
            return f"模拟响应：已处理您的请求 '{prompt_text[:50]}...' \n*注意：这是模拟响应*"

def create_llm(api_key: Optional[str] = None, 
               api_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
               api_model: str = "qwen3-30b-a3b-instruct-2507",
               **kwargs) -> LLM:
    """
    创建LLM实例的工厂函数
    
    Args:
        api_key: API密钥，如果为空则返回模拟LLM
        api_url: API端点URL
        api_model: 模型名称
        **kwargs: 其他配置参数
        
    Returns:
        LLM: LLM实例
    """
    if not api_key or api_key.startswith("your_api_key"):
        logger.warning("未提供有效API Key，使用模拟LLM")
        return MockAliLLM()
    
    try:
        llm = AliLLM(
            api_key=api_key,
            api_url=api_url,
            api_model=api_model,
            **kwargs
        )
        
        # 验证配置
        if llm.validate_config():
            logger.info("阿里云LLM配置验证成功")
            return llm
        else:
            logger.warning("阿里云LLM配置验证失败，使用模拟LLM")
            return MockAliLLM()
            
    except Exception as e:
        logger.error(f"创建阿里云LLM失败: {str(e)}，使用模拟LLM")
        return MockAliLLM()