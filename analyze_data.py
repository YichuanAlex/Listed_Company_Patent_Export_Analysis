import pandas as pd
import numpy as np

# 读取数据
df = pd.read_csv('/Users/jiangzixi/Downloads/上市公司分析/dataset/control_enriched.csv')

print('=== 数据字段详细分析 ===')
print(f'数据集规模: {df.shape[0]} 行 × {df.shape[1]} 列')

print('\n1. 缺失值统计:')
missing = df.isnull().sum()
missing_pct = (missing / len(df) * 100).round(2)
missing_df = pd.DataFrame({'缺失数': missing, '缺失率%': missing_pct})
print(missing_df[missing_df['缺失数'] > 0].sort_values('缺失率%', ascending=False))

print('\n2. 数据类型分布:')
print(df.dtypes.value_counts())

print('\n3. 数值型字段描述统计:')
numeric_cols = df.select_dtypes(include=[np.number]).columns
print(f'数值型字段数量: {len(numeric_cols)}')
if len(numeric_cols) > 0:
    print(df[numeric_cols[:10]].describe())

print('\n4. 分类型字段分析:')
categorical_cols = df.select_dtypes(include=['object']).columns
print(f'分类型字段数量: {len(categorical_cols)}')
for col in categorical_cols:
    print(f'{col}: {df[col].nunique()}个唯一值')

print('\n5. 示例数据:')
print(df.head())