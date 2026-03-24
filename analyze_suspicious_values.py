import pandas as pd
import numpy as np
from collections import Counter

def analyze_suspicious_values(df, threshold=1000):
    """分析异常高频数值"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    suspicious_stats = {}
    
    print('=== 异常高频数字统计分析 ===')
    print(f'检查字段数量: {len(numeric_cols)}')
    
    for i, col in enumerate(numeric_cols):
        if i % 20 == 0:
            print(f'进度: {i}/{len(numeric_cols)}')
        
        # 统计每个值的出现频率
        value_counts = df[col].value_counts()
        
        # 找出出现频率异常高的值（超过阈值）
        suspicious_values = value_counts[value_counts > threshold]
        
        if len(suspicious_values) > 0:
            suspicious_stats[col] = {
                'suspicious_values': suspicious_values.to_dict(),
                'total_suspicious_count': suspicious_values.sum(),
                'percentage': (suspicious_values.sum() / len(df)) * 100
            }
    
    return suspicious_stats

def analyze_zero_patterns(df):
    """分析全0字段和异常0值模式"""
    print('\n=== 全0字段和异常0值模式分析 ===')
    
    zero_analysis = {}
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        zero_count = (df[col] == 0).sum()
        zero_percentage = (zero_count / len(df)) * 100
        
        if zero_percentage > 50:  # 0值超过50%的字段
            zero_analysis[col] = {
                'zero_count': zero_count,
                'zero_percentage': zero_percentage,
                'non_zero_unique': df[col][df[col] != 0].nunique(),
                'sample_non_zero': df[col][df[col] != 0].iloc[:5].tolist() if len(df[col][df[col] != 0]) > 0 else []
            }
    
    # 按0值比例排序
    zero_analysis = dict(sorted(zero_analysis.items(), key=lambda x: x[1]['zero_percentage'], reverse=True))
    
    print(f'发现 {len(zero_analysis)} 个0值比例超过50%的字段:')
    for col, stats in list(zero_analysis.items())[:10]:  # 显示前10个
        print(f'{col}: {stats["zero_percentage"]:.1f}% 为0, 非0值{stats["non_zero_unique"]}个唯一值')
        if stats['sample_non_zero']:
            print(f'  非0值示例: {stats["sample_non_zero"][:3]}')
    
    return zero_analysis

def analyze_negative_values(df):
    """分析负值情况"""
    print('\n=== 负值情况分析 ===')
    
    negative_analysis = {}
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        negative_count = (df[col] < 0).sum()
        if negative_count > 0:
            negative_percentage = (negative_count / len(df)) * 100
            min_val = df[col].min()
            max_val = df[col].max()
            
            negative_analysis[col] = {
                'negative_count': negative_count,
                'negative_percentage': negative_percentage,
                'min_value': min_val,
                'max_value': max_val
            }
    
    print(f'发现 {len(negative_analysis)} 个字段存在负值:')
    for col, stats in sorted(negative_analysis.items(), key=lambda x: x[1]['negative_percentage'], reverse=True)[:10]:
        print(f'{col}: {stats["negative_percentage"]:.1f}% 负值, 范围 [{stats["min_value"]:.2f}, {stats["max_value"]:.2f}]')
    
    return negative_analysis

# 主分析流程
if __name__ == "__main__":
    # 加载数据
    print("正在加载数据...")
    df = pd.read_csv('/Users/jiangzixi/Downloads/上市公司分析/dataset/control_enriched.csv')
    print(f"数据加载完成: {df.shape[0]} 行 × {df.shape[1]} 列")
    
    # 分析异常高频数值
    suspicious_stats = analyze_suspicious_values(df)
    
    # 分析0值模式
    zero_analysis = analyze_zero_patterns(df)
    
    # 分析负值
    negative_analysis = analyze_negative_values(df)
    
    # 保存分析结果
    print('\n=== 保存分析结果 ===')
    
    with open('/Users/jiangzixi/Downloads/上市公司分析/suspicious_values_analysis.txt', 'w', encoding='utf-8') as f:
        f.write('=== 异常高频数字分析结果 ===\n')
        f.write(f'数据规模: {df.shape[0]} 行 × {df.shape[1]} 列\n\n')
        
        f.write('异常高频数值字段 (出现次数>1000):\n')
        for col, stats in suspicious_stats.items():
            f.write(f'{col}: {len(stats["suspicious_values"])} 个异常值, 总计 {stats["total_suspicious_count"]} 次 ({stats["percentage"]:.2f}%)\n')
            for val, count in list(stats['suspicious_values'].items())[:3]:  # 显示前3个
                f.write(f'  值 {val}: 出现 {count} 次\n')
            f.write('\n')
        
        f.write('\n全0字段分析:\n')
        for col, stats in list(zero_analysis.items())[:10]:
            f.write(f'{col}: {stats["zero_percentage"]:.1f}% 为0值\n')
        
        f.write('\n负值字段分析:\n')
        for col, stats in list(negative_analysis.items())[:10]:
            f.write(f'{col}: {stats["negative_percentage"]:.1f}% 负值\n')
    
    print('分析结果已保存到: suspicious_values_analysis.txt')