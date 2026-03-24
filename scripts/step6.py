
# 生成描述性统计表（论文格式）
print("\n" + "=" * 80)
print("生成表格: Table 1 - 描述性统计")
print("=" * 80)

def create_descriptive_stats(df):
    """生成论文格式的描述性统计表"""
    
    variables = {
        'export_intensity': 'Export Intensity',
        'export_profit_share': 'Export Profit Share', 
        'adoption_ratio': 'Adoption Ratio',
        '年专利总数': 'Patent Stock (count)',
        'ln_patent_stock': 'Ln(Patent Stock)',
        'invention_ratio': 'Invention Ratio',
        'foreign_owned': 'Foreign-owned (dummy)',
        'Size': 'Firm Size (ln assets)',
        'Lev': 'Leverage',
        'ROA': 'ROA',
        '是否制造业': 'Manufacturing (dummy)',
        '高科技行业1': 'High-tech (dummy)',
        'SOE': 'SOE (dummy)'
    }
    
    stats_list = []
    for var, label in variables.items():
        if var in df.columns:
            data = df[var].dropna()
            stats_list.append({
                'Variable': label,
                'N': len(data),
                'Mean': data.mean(),
                'SD': data.std(),
                'Min': data.min(),
                'P25': data.quantile(0.25),
                'Median': data.median(),
                'P75': data.quantile(0.75),
                'Max': data.max()
            })
    
    stats_df = pd.DataFrame(stats_list)
    return stats_df

# 生成描述性统计表
desc_stats = create_descriptive_stats(df_clean)

print("\nTable 1. Descriptive Statistics")
print("-" * 100)
print(desc_stats.to_string(index=False, float_format=lambda x: f'{x:.3f}'))

# 保存为CSV
desc_stats.to_csv(f'{output_dir}/table1_descriptive_statistics.csv', index=False, float_format='%.3f')
print(f"\n✓ Table 1 已保存至: {output_dir}/table1_descriptive_statistics.csv")

# 生成论文格式的LaTeX表格
table1_caption = """
Table 1. Descriptive Statistics

This table presents descriptive statistics for the main variables used in the analysis. 
The sample consists of 61,467 firm-year observations from 2000 to 2024. Export Intensity 
is defined as foreign revenue divided by total revenue; Export Profit Share is foreign 
profit divided by total profit; Adoption Ratio represents the industry-level weighted 
standard adoption rate; Patent Stock measures the cumulative patent applications; 
Foreign-owned is a dummy variable indicating foreign ownership; Size is the natural 
logarithm of total assets; Leverage is total debt divided by total assets; ROA is 
return on assets.
"""
print("\nTable 1 Caption:")
print(table1_caption)
