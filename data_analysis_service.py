"""
数据分析服务模块
提供基于PandasAI的数据分析功能
"""

import pandas as pd
import pandasai as pai
from typing import Dict, List, Any, Optional, Union
import asyncio
import logging
from datetime import datetime
import json
import base64
import os
from pathlib import Path

from ali_llm import create_llm

logger = logging.getLogger(__name__)

class DataAnalysisService:
    """数据分析服务类"""
    
    def __init__(self, llm_config: Optional[Dict[str, Any]] = None):
        """
        初始化数据分析服务
        
        Args:
            llm_config: LLM配置参数，包含api_key, api_url, api_model等
        """
        self.llm_config = llm_config or {}
        self.llm = None
        self._setup_llm()
    
    def _setup_llm(self):
        """设置LLM实例"""
        try:
            # 从配置中提取参数
            api_key = self.llm_config.get('api_key')
            api_url = self.llm_config.get('api_url', 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions')
            api_model = self.llm_config.get('api_model', 'qwen3-30b-a3b-instruct-2507')
            temperature = self.llm_config.get('temperature', 0.7)
            
            # 创建LLM实例
            self.llm = create_llm(
                api_key=api_key,
                api_url=api_url,
                api_model=api_model,
                temperature=temperature
            )
            
            # 配置PandasAI
            pai.config.set({
                "llm": self.llm,
                "save_logs": True,
                "verbose": True
            })
            
            logger.info(f"LLM配置成功，类型: {self.llm.type}")
            
        except Exception as e:
            logger.error(f"LLM配置失败: {str(e)}")
            raise Exception(f"LLM初始化失败: {str(e)}")
    
    def _process_result(self, result: Any, query: str) -> Dict[str, Any]:
        """
        根据结果类型处理返回的数据
        
        Args:
            result: PandasAI返回的结果
            query: 查询内容
            
        Returns:
            Dict: 包含类型和处理后数据的字典
        """
        try:
            # 检查是否是图表类型
            if self._is_chart_result(result):
                return self._handle_chart_result(result, query)
            
            # 检查是否是数据框类型
            elif self._is_dataframe_result(result):
                return self._handle_dataframe_result(result, query)
            
            # 检查是否是数值类型
            elif self._is_numeric_result(result):
                return self._handle_numeric_result(result, query)
            
            # 默认作为文本类型处理
            else:
                return self._handle_text_result(result, query)
                
        except Exception as e:
            logger.error(f"处理结果时出错: {str(e)}")
            return {
                "type": "error",
                "data": f"结果处理失败: {str(e)}",
                "query": query
            }
    
    def _is_chart_result(self, result: Any) -> bool:
        """检查结果是否为图表类型"""
        # 检查是否有Chart属性或相关属性
        if hasattr(result, 'type') and 'chart' in str(result.type).lower():
            return True
        
        # 检查是否有图片路径属性
        if hasattr(result, 'value') and isinstance(result.value, str):
            value = result.value
            # 检查是否为图片文件路径
            if any(ext in value.lower() for ext in ['.png', '.jpg', '.jpeg', '.svg', '.pdf']):
                return True
        
        # 检查是否直接为图片路径
        if isinstance(result, str) and any(ext in result.lower() for ext in ['.png', '.jpg', '.jpeg', '.svg', '.pdf']):
            return True
            
        return False
    
    def _is_dataframe_result(self, result: Any) -> bool:
        """检查结果是否为数据框类型"""
        if hasattr(result, 'value'):
            return isinstance(result.value, (pd.DataFrame, dict, list))
        return isinstance(result, (pd.DataFrame, dict, list))
    
    def _is_numeric_result(self, result: Any) -> bool:
        """检查结果是否为数值类型"""
        if hasattr(result, 'value'):
            return isinstance(result.value, (int, float, complex))
        return isinstance(result, (int, float, complex))
    
    def _handle_chart_result(self, result: Any, query: str) -> Dict[str, Any]:
        """处理图表类型的结果"""
        try:
            # 获取图片路径
            image_path = None
            if hasattr(result, 'value') and isinstance(result.value, str):
                image_path = result.value
            elif isinstance(result, str):
                image_path = result
            
            if not image_path or not os.path.exists(image_path):
                return {
                    "type": "error",
                    "data": "图表文件不存在或路径无效",
                    "query": query
                }
            
            # 读取图片并转换为base64
            with open(image_path, 'rb') as image_file:
                image_data = image_file.read()
                base64_data = base64.b64encode(image_data).decode('utf-8')
            
            # 获取文件扩展名来确定数据类型
            file_ext = Path(image_path).suffix.lower()
            mime_type = {
                '.png': 'image/png',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.svg': 'image/svg+xml',
                '.pdf': 'application/pdf'
            }.get(file_ext, 'image/png')
            
            # 删除原始文件
            try:
                os.remove(image_path)
                logger.info(f"已删除临时图表文件: {image_path}")
            except Exception as e:
                logger.warning(f"删除临时文件失败: {e}")
            
            return {
                "type": "chart",
                "data": f"data:{mime_type};base64,{base64_data}",
                "query": query,
                "original_path": image_path
            }
            
        except Exception as e:
            logger.error(f"处理图表结果时出错: {str(e)}")
            return {
                "type": "error",
                "data": f"图表处理失败: {str(e)}",
                "query": query
            }
    
    def _handle_dataframe_result(self, result: Any, query: str) -> Dict[str, Any]:
        """处理数据框类型的结果"""
        try:
            data = result.value if hasattr(result, 'value') else result
            
            if isinstance(data, pd.DataFrame):
                # 转换DataFrame为JSON格式
                return {
                    "type": "dataframe",
                    "data": {
                        "columns": data.columns.tolist(),
                        "index": data.index.tolist(),
                        "values": data.values.tolist(),
                        "dtypes": data.dtypes.astype(str).to_dict()
                    },
                    "query": query
                }
            elif isinstance(data, dict):
                return {
                    "type": "dict",
                    "data": data,
                    "query": query
                }
            elif isinstance(data, list):
                return {
                    "type": "list",
                    "data": data,
                    "query": query
                }
            else:
                return {
                    "type": "unknown_data",
                    "data": str(data),
                    "query": query
                }
                
        except Exception as e:
            logger.error(f"处理数据框结果时出错: {str(e)}")
            return {
                "type": "error",
                "data": f"数据框处理失败: {str(e)}",
                "query": query
            }
    
    def _handle_numeric_result(self, result: Any, query: str) -> Dict[str, Any]:
        """处理数值类型的结果"""
        try:
            data = result.value if hasattr(result, 'value') else result
            return {
                "type": "numeric",
                "data": data,
                "query": query
            }
        except Exception as e:
            logger.error(f"处理数值结果时出错: {str(e)}")
            return {
                "type": "error",
                "data": f"数值处理失败: {str(e)}",
                "query": query
            }
    
    def _handle_text_result(self, result: Any, query: str) -> Dict[str, Any]:
        """处理文本类型的结果"""
        try:
            data = result.value if hasattr(result, 'value') else result
            return {
                "type": "text",
                "data": str(data),
                "query": query
            }
        except Exception as e:
            logger.error(f"处理文本结果时出错: {str(e)}")
            return {
                "type": "error",
                "data": f"文本处理失败: {str(e)}",
                "query": query
            }
    
    def _create_dataframes(self, data_list: List[Dict[str, List[Any]]]) -> List[pai.DataFrame]:
        """
        从字典数据列表创建多个PandasAI DataFrame
        
        Args:
            data_list: 字典格式的数据列表，每个字典的键为列名，值为数据列表
            
        Returns:
            List[pai.DataFrame]: PandasAI DataFrame实例列表
        """
        try:
            if not data_list:
                raise ValueError("数据列表不能为空")
            
            dataframes = []
            
            for i, data in enumerate(data_list):
                # 验证单个数据格式
                if not data:
                    raise ValueError(f"第{i+1}个数据集不能为空")
                
                # 检查所有列的长度是否一致
                lengths = [len(v) for v in data.values() if isinstance(v, list)]
                if len(set(lengths)) > 1:
                    raise ValueError(f"第{i+1}个数据集中所有列的数据长度必须一致")
                
                # 创建pandas DataFrame
                df = pd.DataFrame(data)
                
                # 转换为PandasAI DataFrame
                pai_df = pai.DataFrame(df)
                dataframes.append(pai_df)
                
                logger.info(f"成功创建第{i+1}个DataFrame，形状: {df.shape}")
                logger.debug(f"第{i+1}个DataFrame列: {list(df.columns)}")
            
            return dataframes
            
        except Exception as e:
            logger.error(f"创建DataFrame列表失败: {str(e)}")
            raise Exception(f"数据格式错误: {str(e)}")
    
    async def analyze_multiple(self, data_list: List[Dict[str, List[Any]]], query: str) -> Dict[str, Any]:
        """
        执行多个DataFrame的数据分析
        
        Args:
            data_list: 数据字典列表
            query: 查询问题或指令
            
        Returns:
            Dict[str, Any]: 包含类型和数据的结果字典
        """
        try:
            logger.info(f"开始多个DataFrame数据分析，查询: {query}")
            
            # 创建多个DataFrame
            dataframes = self._create_dataframes(data_list)
            
            # 在线程池中执行分析（因为PandasAI可能是同步的）
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._execute_multiple_analysis, dataframes, query)
            
            logger.info("多个DataFrame数据分析完成")
            return result
            
        except Exception as e:
            logger.error(f"多个DataFrame数据分析失败: {str(e)}")
            return {
                "type": "error",
                "data": f"分析执行失败: {str(e)}",
                "query": query
            }
    
    def _execute_multiple_analysis(self, dataframes: List[pai.DataFrame], query: str) -> Dict[str, Any]:
        """
        执行实际的多个DataFrame分析操作
        
        Args:
            dataframes: PandasAI DataFrame列表
            query: 查询内容
            
        Returns:
            Dict[str, Any]: 包含类型和数据的结果字典
        """
        try:
            # 使用pai.chat方式执行查询，传入多个DataFrame
            result = pai.chat(query, *dataframes)
            
            # 根据结果类型进行处理
            return self._process_result(result, query)
                
        except Exception as e:
            logger.error(f"执行多个DataFrame分析时出错: {str(e)}")
            # 如果分析失败，返回错误信息
            return {
                "type": "error",
                "data": f"分析失败: {str(e)}",
                "query": query,
                "fallback": self._fallback_multiple_analysis(dataframes, query)
            }
    
    def _fallback_analysis(self, df: pai.DataFrame, query: str) -> str:
        """
        降级分析：当AI分析失败时提供基础统计信息
        
        Args:
            df: PandasAI DataFrame
            query: 查询内容
            
        Returns:
            str: 基础分析结果
        """
        try:
            # 获取底层的pandas DataFrame
            pandas_df = df.dataframe if hasattr(df, 'dataframe') else df
            
            analysis_result = []
            analysis_result.append(f"数据分析结果（查询：{query}）")
            analysis_result.append("=" * 50)
            
            # 基本信息
            analysis_result.append(f"数据形状：{pandas_df.shape}")
            analysis_result.append(f"列名：{list(pandas_df.columns)}")
            
            # 数值列统计
            numeric_cols = pandas_df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                analysis_result.append("\n数值列统计：")
                for col in numeric_cols:
                    stats = pandas_df[col].describe()
                    analysis_result.append(f"  {col}:")
                    analysis_result.append(f"    平均值: {stats['mean']:.2f}")
                    analysis_result.append(f"    中位数: {stats['50%']:.2f}")
                    analysis_result.append(f"    最小值: {stats['min']}")
                    analysis_result.append(f"    最大值: {stats['max']}")
            
            # 文本列信息
            text_cols = pandas_df.select_dtypes(include=['object']).columns
            if len(text_cols) > 0:
                analysis_result.append("\n文本列信息：")
                for col in text_cols:
                    unique_count = pandas_df[col].nunique()
                    analysis_result.append(f"  {col}: {unique_count} 个唯一值")
            
            analysis_result.append("\n注意：这是基础统计分析结果，AI分析功能可能需要正确的API配置。")
            
            return "\n".join(analysis_result)
            
        except Exception as e:
            return f"分析失败，原因：{str(e)}\n请检查数据格式和API配置。"
    
    def _fallback_multiple_analysis(self, dataframes: List[pai.DataFrame], query: str) -> str:
        """
        降级分析：当AI分析失败时提供多个DataFrame的基础统计信息
        
        Args:
            dataframes: PandasAI DataFrame列表
            query: 查询内容
            
        Returns:
            str: 基础分析结果
        """
        try:
            analysis_result = []
            analysis_result.append(f"多个DataFrame数据分析结果（查询：{query}）")
            analysis_result.append("=" * 60)
            
            for i, df in enumerate(dataframes):
                # 获取底层的pandas DataFrame
                pandas_df = df.dataframe if hasattr(df, 'dataframe') else df
                
                analysis_result.append(f"\n数据集 {i+1}:")
                analysis_result.append("-" * 30)
                
                # 基本信息
                analysis_result.append(f"数据形状：{pandas_df.shape}")
                analysis_result.append(f"列名：{list(pandas_df.columns)}")
                
                # 数值列统计
                numeric_cols = pandas_df.select_dtypes(include=['number']).columns
                if len(numeric_cols) > 0:
                    analysis_result.append("数值列统计：")
                    for col in numeric_cols:
                        stats = pandas_df[col].describe()
                        analysis_result.append(f"  {col}:")
                        analysis_result.append(f"    平均值: {stats['mean']:.2f}")
                        analysis_result.append(f"    中位数: {stats['50%']:.2f}")
                        analysis_result.append(f"    最小值: {stats['min']}")
                        analysis_result.append(f"    最大值: {stats['max']}")
                
                # 文本列信息
                text_cols = pandas_df.select_dtypes(include=['object']).columns
                if len(text_cols) > 0:
                    analysis_result.append("文本列信息：")
                    for col in text_cols:
                        unique_count = pandas_df[col].nunique()
                        analysis_result.append(f"  {col}: {unique_count} 个唯一值")
            
            analysis_result.append("\n注意：这是基础统计分析结果，AI分析功能可能需要正确的API配置。")
            
            return "\n".join(analysis_result)
            
        except Exception as e:
            return f"多个DataFrame分析失败，原因：{str(e)}\n请检查数据格式和API配置。"
    
    async def analyze(self, data: Dict[str, List[Any]], query: str) -> Dict[str, Any]:
        """
        执行单个DataFrame的数据分析（保持向后兼容性）
        
        Args:
            data: 数据字典
            query: 查询问题或指令
            
        Returns:
            Dict[str, Any]: 包含类型和数据的结果字典
        """
        try:
            logger.info(f"开始单个DataFrame数据分析，查询: {query}")
            
            # 创建单个DataFrame
            df = self._create_dataframe(data)
            
            # 在线程池中执行分析（因为PandasAI可能是同步的）
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, self._execute_analysis, df, query)
            
            logger.info("单个DataFrame数据分析完成")
            return result
            
        except Exception as e:
            logger.error(f"单个DataFrame数据分析失败: {str(e)}")
            return {
                "type": "error",
                "data": f"分析执行失败: {str(e)}",
                "query": query
            }
    
    def _create_dataframe(self, data: Dict[str, List[Any]]) -> pai.DataFrame:
        """
        从字典数据创建单个PandasAI DataFrame
        
        Args:
            data: 字典格式的数据，键为列名，值为数据列表
            
        Returns:
            pai.DataFrame: PandasAI DataFrame实例
        """
        try:
            # 验证数据格式
            if not data:
                raise ValueError("数据不能为空")
            
            # 检查所有列的长度是否一致
            lengths = [len(v) for v in data.values() if isinstance(v, list)]
            if len(set(lengths)) > 1:
                raise ValueError("所有列的数据长度必须一致")
            
            # 创建pandas DataFrame
            df = pd.DataFrame(data)
            
            # 转换为PandasAI DataFrame
            pai_df = pai.DataFrame(df)
            
            logger.info(f"成功创建单个DataFrame，形状: {df.shape}")
            logger.debug(f"DataFrame列: {list(df.columns)}")
            
            return pai_df
            
        except Exception as e:
            logger.error(f"创建单个DataFrame失败: {str(e)}")
            raise Exception(f"数据格式错误: {str(e)}")
    
    def _execute_analysis(self, df: pai.DataFrame, query: str) -> Dict[str, Any]:
        """
        执行实际的单个DataFrame分析操作
        
        Args:
            df: PandasAI DataFrame
            query: 查询内容
            
        Returns:
            Dict[str, Any]: 包含类型和数据的结果字典
        """
        try:
            # 执行查询
            result = df.chat(query)
            
            # 根据结果类型进行处理
            return self._process_result(result, query)
                
        except Exception as e:
            logger.error(f"执行单个DataFrame分析时出错: {str(e)}")
            # 如果分析失败，返回错误信息
            return {
                "type": "error",
                "data": f"分析失败: {str(e)}",
                "query": query,
                "fallback": self._fallback_analysis(df, query)
            }
    
    def get_llm_info(self) -> Dict[str, Any]:
        """获取当前LLM的信息"""
        return {
            "type": self.llm.type if self.llm else "未配置",
            "model": getattr(self.llm, 'api_model', '未知'),
            "config": self.llm_config
        }

class DataValidationService:
    """数据验证服务类"""
    
    @staticmethod
    def validate_dataframe_data(data: Dict[str, List[Any]]) -> Dict[str, Any]:
        """
        验证单个DataFrame数据的有效性
        
        Args:
            data: 待验证的数据
            
        Returns:
            Dict: 验证结果，包含is_valid和错误信息
        """
        try:
            if not isinstance(data, dict):
                return {"is_valid": False, "error": "数据必须是字典格式"}
            
            if not data:
                return {"is_valid": False, "error": "数据不能为空"}
            
            # 检查列数据
            for column, values in data.items():
                if not isinstance(values, list):
                    return {"is_valid": False, "error": f"列 '{column}' 的值必须是列表格式"}
            
            # 检查数据长度一致性
            lengths = [len(v) for v in data.values()]
            if len(set(lengths)) > 1:
                return {"is_valid": False, "error": "所有列的数据长度必须一致"}
            
            # 检查是否有数据
            if lengths and lengths[0] == 0:
                return {"is_valid": False, "error": "数据列不能为空"}
            
            return {"is_valid": True, "rows": lengths[0] if lengths else 0, "columns": len(data)}
            
        except Exception as e:
            return {"is_valid": False, "error": f"数据验证异常: {str(e)}"}
    
    @staticmethod
    def validate_multiple_dataframe_data(data_list: List[Dict[str, List[Any]]]) -> Dict[str, Any]:
        """
        验证多个DataFrame数据的有效性
        
        Args:
            data_list: 待验证的数据列表
            
        Returns:
            Dict: 验证结果，包含is_valid和错误信息
        """
        try:
            if not isinstance(data_list, list):
                return {"is_valid": False, "error": "数据必须是列表格式"}
            
            if not data_list:
                return {"is_valid": False, "error": "数据列表不能为空"}
            
            total_dataframes = len(data_list)
            
            # 验证每个数据集
            for i, data in enumerate(data_list):
                validation_result = DataValidationService.validate_dataframe_data(data)
                if not validation_result["is_valid"]:
                    return {
                        "is_valid": False, 
                        "error": f"第{i+1}个数据集验证失败: {validation_result['error']}"
                    }
            
            return {
                "is_valid": True, 
                "dataframes_count": total_dataframes,
                "message": f"成功验证{total_dataframes}个数据集"
            }
            
        except Exception as e:
            return {"is_valid": False, "error": f"多个数据集验证异常: {str(e)}"}
    
    @staticmethod
    def validate_query(query: str) -> Dict[str, Any]:
        """
        验证查询内容的有效性
        
        Args:
            query: 查询字符串
            
        Returns:
            Dict: 验证结果
        """
        if not query or not query.strip():
            return {"is_valid": False, "error": "查询内容不能为空"}
        
        if len(query.strip()) < 2:
            return {"is_valid": False, "error": "查询内容过短"}
        
        if len(query) > 1000:
            return {"is_valid": False, "error": "查询内容过长（最大1000字符）"}
        
        return {"is_valid": True, "length": len(query)}