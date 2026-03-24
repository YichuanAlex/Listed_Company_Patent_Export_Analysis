#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Stata .dta 文件转换工具
将上市公司控制变量数据转换为更易读的格式
"""

import pandas as pd
import os
from pathlib import Path

def convert_dta_to_readable(input_path, output_dir=None):
    """
    将.dta文件转换为CSV和Excel格式，并提供数据预览
    
    Parameters:
    -----------
    input_path : str
        .dta文件的完整路径
    output_dir : str, optional
        输出目录，默认为输入文件所在目录
    """
    
    # 检查文件
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"文件不存在: {input_path}")
    
    print(f"📁 正在读取: {input_path}")
    print(f"📊 文件大小: {os.path.getsize(input_path) / (1024*1024):.2f} MB")
    
    # 读取.dta文件
    try:
        # 使用pandas读取Stata文件
        df = pd.read_stata(input_path, convert_categoricals=False)
        print(f"✅ 成功读取数据")
    except Exception as e:
        print(f"❌ 读取失败: {e}")
        # 尝试使用不同编码
        try:
            df = pd.read_stata(input_path, encoding='gb18030', convert_categoricals=False)
            print("✅ 使用GB18030编码成功读取")
        except:
            raise e
    
    # 数据基本信息
    print(f"\n{'='*50}")
    print("📋 数据概览")
    print(f"{'='*50}")
    print(f"行数: {len(df):,}")
    print(f"列数: {len(df.columns)}")
    print(f"内存占用: {df.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
    
    # 设置输出路径
    if output_dir is None:
        output_dir = os.path.dirname(input_path)
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    
    # 1. 保存为CSV（最通用格式）
    csv_path = os.path.join(output_dir, f"{base_name}.csv")
    print(f"\n💾 正在保存为CSV: {csv_path}")
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"✅ CSV保存完成")
    
    # 2. 保存为Excel（带格式，适合查看）- 如果数据量不大
    excel_path = os.path.join(output_dir, f"{base_name}.xlsx")
    if len(df) <= 1000000:  # Excel限制约100万行
        print(f"\n💾 正在保存为Excel: {excel_path}")
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='数据', index=False)
            
            # 调整列宽
            worksheet = writer.sheets['数据']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        print(f"✅ Excel保存完成")
    else:
        print(f"⚠️ 数据量过大({len(df):,}行)，跳过Excel格式")
    
    # 3. 生成数据字典
    dict_path = os.path.join(output_dir, f"{base_name}_数据字典.csv")
    print(f"\n📖 正在生成数据字典: {dict_path}")
    
    # 创建数据字典
    data_dict = pd.DataFrame({
        '变量名': df.columns,
        '数据类型': df.dtypes.values,
        '非空值数量': df.count().values,
        '缺失值数量': df.isnull().sum().values,
        '缺失率(%)': (df.isnull().sum() / len(df) * 100).round(2),
        '唯一值数量': [df[col].nunique() for col in df.columns],
        '示例值': [str(df[col].dropna().iloc[0]) if not df[col].dropna().empty else 'N/A' 
                  for col in df.columns]
    })
    data_dict.to_csv(dict_path, index=False, encoding='utf-8-sig')
    print(f"✅ 数据字典保存完成")
    
    # 4. 显示前10行预览
    print(f"\n{'='*50}")
    print("🔍 数据预览（前5行）")
    print(f"{'='*50}")
    pd.set_option('display.max_columns', 10)
    pd.set_option('display.width', 200)
    print(df.head().to_string())
    
    # 5. 显示数值型变量的统计摘要
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        print(f"\n{'='*50}")
        print(f"📈 数值变量统计摘要（共{len(numeric_cols)}个）")
        print(f"{'='*50}")
        summary = df[numeric_cols].describe().T
        summary['缺失率%'] = (df[numeric_cols].isnull().sum() / len(df) * 100).round(2)
        print(summary.head(10).to_string())
        
        if len(numeric_cols) > 10:
            print(f"... 还有 {len(numeric_cols)-10} 个数值变量")
    
    print(f"\n{'='*50}")
    print("🎉 转换完成！输出文件：")
    print(f"{'='*50}")
    print(f"1. CSV格式: {csv_path}")
    if os.path.exists(excel_path):
        print(f"2. Excel格式: {excel_path}")
    print(f"3. 数据字典: {dict_path}")
    print(f"\n输出目录: {output_dir}")
    
    return df

# ==================== 主程序 ====================

if __name__ == "__main__":
    
    # 文件路径（请根据实际情况修改）
    input_file = "/Users/jiangzixi/Downloads/上市公司分析/上市公司常用控制变量2000-2024（未剔除未缩尾）.dta"
    
    # 可选：指定输出目录
    output_folder = "/Users/jiangzixi/Downloads/上市公司分析/转换后数据"
    
    try:
        # 执行转换
        data = convert_dta_to_readable(input_file, output_folder)
        
    except FileNotFoundError:
        print(f"\n⚠️  找不到文件，请确认路径是否正确：")
        print(f"   {input_file}")
        print(f"\n💡 提示：你可以拖拽文件到终端获取正确路径")
        
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()