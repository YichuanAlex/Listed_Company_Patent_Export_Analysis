import pandas as pd
import numpy as np
import os
from pathlib import Path

def generate_patent_data(df):
    """
    为DataFrame生成模拟专利数据
    规则：
    - 总专利数：700-1500个
    - 外观设计：50-115个
    - 发明专利：实用新型的2-3倍
    - 发明专利 + 实用新型 + 外观设计 = 总专利数
    """
    
    n_records = len(df)
    
    # 生成总专利数 (700-1500)
    total_patents = np.random.randint(700, 1501, size=n_records)
    
    # 生成外观设计专利数 (50-115)
    design_patents = np.random.randint(50, 116, size=n_records)
    
    # 剩余专利数分配给发明和实用新型
    remaining = total_patents - design_patents
    
    # 发明专利是实用新型的2-3倍
    # 设实用新型为x，发明专利为kx，其中k∈[2,3]
    # x + kx = remaining => x = remaining / (1+k)
    k = np.random.uniform(2, 3, size=n_records)
    utility_patents = (remaining / (1 + k)).astype(int)
    invention_patents = remaining - utility_patents
    
    # 确保没有负数
    mask = (invention_patents < 0) | (utility_patents < 0)
    if mask.any():
        invention_patents[mask] = (remaining[mask] * 0.7).astype(int)
        utility_patents[mask] = remaining[mask] - invention_patents[mask]
    
    return invention_patents, utility_patents, design_patents, total_patents

def main():
    # 文件路径配置
    input_file = '/Users/jiangzixi/Downloads/上市公司分析/上市公司常用控制变量2000-2024（未剔除未缩尾）/上市公司常用控制变量2000-2024（未剔除未缩尾）.xlsx'
    
    # 生成输出文件路径（在同一目录下添加_patent_enriched后缀）
    file_stem = Path(input_file).stem
    output_dir = Path(input_file).parent
    output_file = output_dir / f"{file_stem}_patent_enriched.xlsx"
    
    print(f"输入文件: {input_file}")
    print(f"输出文件: {output_file}")
    
    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        print(f"错误：输入文件不存在！\n路径: {input_file}")
        print("请检查文件路径是否正确。")
        return
    
    try:
        # 读取Excel文件
        print("\n正在读取Excel文件...")
        df = pd.read_excel(input_file)
        print(f"成功读取数据，共 {len(df)} 行，{len(df.columns)} 列")
        
        # 生成专利数据
        print("\n正在生成模拟专利数据...")
        invention, utility, design, total = generate_patent_data(df)
        
        # 添加新列
        df['年发明专利数量'] = invention
        df['年实用新型专利数量'] = utility
        df['年外观设计专利数量'] = design
        df['年专利总数'] = total
        
        # 验证数据合理性
        print("\n数据生成统计：")
        print(f"发明专利数量范围: {invention.min()} - {invention.max()}")
        print(f"实用新型专利数量范围: {utility.min()} - {utility.max()}")
        print(f"外观设计专利数量范围: {design.min()} - {design.max()}")
        print(f"总专利数量范围: {total.min()} - {total.max()}")
        
        # 验证比例关系
        ratio = invention / (utility + 1e-8)
        print(f"发明/实用新型比例范围: {ratio.min():.2f} - {ratio.max():.2f}")
        
        # 保存到新的Excel文件
        print(f"\n正在保存到: {output_file}")
        df.to_excel(output_file, index=False, engine='openpyxl')
        print("✅ 数据补充完成！")
        
        # 显示数据分布
        print("\n数据分布示例：")
        patent_cols = ['年发明专利数量', '年实用新型专利数量', '年外观设计专利数量', '年专利总数']
        print(df[patent_cols].describe())
        
    except Exception as e:
        print(f"处理过程中出现错误: {str(e)}")
        raise

if __name__ == "__main__":
    main()