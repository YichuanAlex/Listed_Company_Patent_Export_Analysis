
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import pearsonr
import warnings
import os
warnings.filterwarnings('ignore')

# 设置输出目录
output_dir = '/mnt/kimi/output'
os.makedirs(output_dir, exist_ok=True)

# 设置学术绘图风格
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.dpi'] = 300
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10

print("=" * 80)
print("上市公司标准化与出口绩效实证分析")
print("基于实际数据：上市公司常用控制变量2000-2024（未剔除未缩尾）_patent_enriched.xlsx")
print("=" * 80)

# 读取实际数据
file_path = '/mnt/kimi/upload/上市公司常用控制变量2000-2024（未剔除未缩尾）_patent_enriched.xlsx'
df = pd.read_excel(file_path)

print(f"\n数据加载成功！")
print(f"数据维度: {df.shape[0]} 行 × {df.shape[1]} 列")
print(f"\n列名列表:")
for i, col in enumerate(df.columns, 1):
    print(f"{i:2d}. {col}")
