
# 进一步数据清洗和变量构建
print("\n" + "=" * 80)
print("第二步：构建分析变量")
print("=" * 80)

# 1. 处理出口利润占比的极端异常值（可能是数据录入错误）
print("\n出口利润占比异常值检查:")
print(f"  小于-1的观测数: {(df_clean['export_profit_share'] < -1).sum()}")
print(f"  大于10的观测数: {(df_clean['export_profit_share'] > 10).sum()}")

# 删除极端异常值（保留-1到2之间的合理范围）
df_clean = df_clean[(df_clean['export_profit_share'] >= -1) & (df_clean['export_profit_share'] <= 2)]
print(f"  删除极端异常值后剩余: {len(df_clean)} 行")

# 2. 创建关键变量
print("\n构建分析变量:")

# 外资身份（根据SOE反向推断，或者根据其他信息）
# 这里使用SOE=0作为非国企，结合其他特征判断外资
df_clean['foreign_owned'] = ((df_clean['SOE'] == 0) & (df_clean['是否金融业'] == 0)).astype(int)
print(f"  Foreign-owned (推断): {(df_clean['foreign_owned']==1).sum()} 家企业 ({(df_clean['foreign_owned']==1).mean()*100:.1f}%)")

# 专利存量（使用年专利总数的对数作为代理）
df_clean['patent_stock'] = df_clean['年专利总数']
df_clean['ln_patent_stock'] = np.log(df_clean['patent_stock'] + 1)
print(f"  Patent stock: 均值={df_clean['patent_stock'].mean():.1f}, 中位数={df_clean['patent_stock'].median():.1f}")

# 发明专利占比（重新计算）
df_clean['invention_ratio'] = df_clean['年发明专利数量'] / (df_clean['年专利总数'] + 1e-6)
print(f"  Invention ratio: 均值={df_clean['invention_ratio'].mean():.3f}")

# 行业代码处理（提取前两位）
df_clean['industry_2digit'] = df_clean['Ind'].astype(str).str[:2]
print(f"  行业分类数: {df_clean['industry_2digit'].nunique()} 个")

# 3. 按年份和行业构建面板数据特征
print("\n面板数据特征:")
print(f"  年份范围: {df_clean['year'].min()} - {df_clean['year'].max()}")
print(f"  企业数量: {df_clean['stkcd'].nunique()}")
print(f"  平均每年每家企业观测数: {len(df_clean) / df_clean['stkcd'].nunique():.2f}")

# 4. 最终描述性统计
print("\n\n清洗后核心变量描述性统计:")
core_vars_final = ['export_intensity', 'export_profit_share', 'adoption_ratio', 
                   'patent_stock', 'invention_ratio', 'foreign_owned', 'Size', 'Lev', 'ROA']
print(df_clean[core_vars_final].describe().round(4))
