"""
字体配置模块
确保matplotlib和其他绘图库能正确显示中文
"""

import matplotlib
import matplotlib.pyplot as plt
import logging

logger = logging.getLogger(__name__)

def setup_chinese_fonts():
    """配置中文字体支持"""
    try:
        # 设置中文字体
        chinese_fonts = [
            'WenQuanYi Zen Hei',      # 文泉驿正黑
            'WenQuanYi Micro Hei',    # 文泉驿微米黑
            'Noto Sans CJK SC',       # 思源黑体简体中文
            'DejaVu Sans',            # 备用字体
            'Liberation Sans',        # 备用字体
            'Arial Unicode MS',       # Windows备用字体
            'SimHei',                 # Windows中文字体
            'Microsoft YaHei'         # Windows中文字体
        ]
        
        # 配置matplotlib
        matplotlib.rcParams['font.sans-serif'] = chinese_fonts
        matplotlib.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
        matplotlib.rcParams['font.size'] = 10
        
        # 测试字体是否可用
        available_fonts = []
        for font in chinese_fonts:
            try:
                # 尝试使用字体
                test_fig, test_ax = plt.subplots(figsize=(1, 1))
                test_ax.text(0.5, 0.5, '测试中文字体', fontfamily=font)
                available_fonts.append(font)
                plt.close(test_fig)
                break  # 找到可用字体就停止
            except Exception:
                continue
        
        if available_fonts:
            logger.info(f"成功配置中文字体: {available_fonts[0]}")
        else:
            logger.warning("未找到合适的中文字体，可能影响图表中文显示")
            
        return True
        
    except Exception as e:
        logger.error(f"配置中文字体时发生错误: {str(e)}")
        return False

def get_chinese_font_info():
    """获取当前中文字体配置信息"""
    return {
        "current_font": matplotlib.rcParams['font.sans-serif'],
        "unicode_minus": matplotlib.rcParams['axes.unicode_minus'],
        "font_size": matplotlib.rcParams['font.size']
    }

# 模块导入时自动配置
if __name__ != "__main__":
    setup_chinese_fonts()