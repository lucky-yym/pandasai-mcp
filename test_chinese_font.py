"""
测试中文字体配置和图表生成
"""

import matplotlib.pyplot as plt
import matplotlib
import numpy as np
import os

def test_chinese_font():
    """测试中文字体配置"""
    print("🔍 检查当前字体配置...")
    print(f"当前字体设置: {matplotlib.rcParams['font.sans-serif']}")
    print(f"负号显示设置: {matplotlib.rcParams['axes.unicode_minus']}")
    
    # 测试生成包含中文的图表
    print("\n📊 生成测试图表...")
    
    # 创建测试数据
    categories = ['销售部', '研发部', '市场部', '人事部', '财务部']
    values = [23, 45, 56, 78, 32]
    
    # 创建图表
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # 柱状图
    bars = ax1.bar(categories, values, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57'])
    ax1.set_title('各部门销售额统计', fontsize=14, fontweight='bold')
    ax1.set_ylabel('销售额 (万元)', fontsize=12)
    ax1.set_xlabel('部门', fontsize=12)
    
    # 添加数值标签
    for bar, value in zip(bars, values):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, 
                f'{value}万', ha='center', va='bottom', fontsize=10)
    
    # 饼图
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57']
    wedges, texts, autotexts = ax2.pie(values, labels=categories, colors=colors, 
                                      autopct='%1.1f%%', startangle=90)
    ax2.set_title('各部门销售额占比', fontsize=14, fontweight='bold')
    
    # 设置饼图文字样式
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
    
    plt.tight_layout()
    
    # 保存图表
    output_path = '/app/charts/chinese_font_test.png'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    print(f"✅ 测试图表已保存到: {output_path}")
    
    # 如果不在容器中，也保存到当前目录
    if not os.path.exists('/app'):
        local_path = 'chinese_font_test.png'
        plt.savefig(local_path, dpi=150, bbox_inches='tight', facecolor='white')
        print(f"✅ 测试图表也已保存到: {local_path}")
    
    plt.close()
    
    return True

def test_line_chart():
    """测试带中文的折线图"""
    print("\n📈 生成中文折线图...")
    
    # 创建测试数据
    months = ['1月', '2月', '3月', '4月', '5月', '6月']
    sales_data = [120, 135, 158, 142, 178, 195]
    profit_data = [45, 52, 61, 58, 72, 85]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # 绘制折线图
    line1 = ax.plot(months, sales_data, marker='o', linewidth=2, 
                   label='销售额', color='#4ECDC4')
    line2 = ax.plot(months, profit_data, marker='s', linewidth=2, 
                   label='利润', color='#FF6B6B')
    
    # 设置标题和标签
    ax.set_title('2024年上半年销售与利润趋势', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('月份', fontsize=12)
    ax.set_ylabel('金额 (万元)', fontsize=12)
    
    # 添加网格
    ax.grid(True, alpha=0.3)
    
    # 添加图例
    ax.legend(fontsize=12)
    
    # 添加数值标签
    for i, (month, sales, profit) in enumerate(zip(months, sales_data, profit_data)):
        ax.annotate(f'{sales}万', (i, sales), textcoords="offset points", 
                   xytext=(0,10), ha='center', fontsize=9)
        ax.annotate(f'{profit}万', (i, profit), textcoords="offset points", 
                   xytext=(0,10), ha='center', fontsize=9)
    
    plt.tight_layout()
    
    # 保存图表
    output_path = '/app/charts/chinese_line_chart.png'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    print(f"✅ 折线图已保存到: {output_path}")
    
    # 如果不在容器中，也保存到当前目录
    if not os.path.exists('/app'):
        local_path = 'chinese_line_chart.png'
        plt.savefig(local_path, dpi=150, bbox_inches='tight', facecolor='white')
        print(f"✅ 折线图也已保存到: {local_path}")
    
    plt.close()
    
    return True

def main():
    """主测试函数"""
    print("=" * 60)
    print("🔥 中文字体配置测试")
    print("=" * 60)
    
    try:
        # 导入字体配置
        try:
            import font_config
            print("✅ 字体配置模块加载成功")
        except ImportError:
            print("⚠️  字体配置模块未找到，使用默认配置")
        
        # 执行测试
        test_chinese_font()
        test_line_chart()
        
        print("\n" + "=" * 60)
        print("🎉 所有测试完成！")
        print("📊 检查生成的图表文件确认中文显示是否正常")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()