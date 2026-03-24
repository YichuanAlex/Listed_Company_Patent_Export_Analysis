
# 图3: 核心变量相关性热力图
corr_vars = ['export_intensity', 'export_profit_share', 'adoption_ratio', 
             'patent_stock', 'ln_patent_stock', 'invention_ratio', 
             'foreign_owned', 'Size', 'Lev', 'ROA', '是否制造业', '高科技行业1']

corr_matrix = df[corr_vars].corr()

fig, ax = plt.subplots(figsize=(12, 10))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)  # 只显示下三角

sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.3f', cmap='RdBu_r',
            center=0, square=True, linewidths=0.5, cbar_kws={"shrink": 0.8},
            annot_kws={'size': 9}, ax=ax)

ax.set_title('Correlation Matrix of Key Variables', fontsize=14, fontweight='bold', pad=20)

# 旋转标签
plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)

plt.tight_layout()
plt.savefig(f'{output_dir}/figure3_correlation_matrix.png', dpi=300, bbox_inches='tight')
plt.savefig(f'{output_dir}/figure3_correlation_matrix.pdf', bbox_inches='tight')
plt.show()

print("✓ Figure 3 saved: 相关性矩阵图")

# 输出相关系数表
print("\n主要变量相关系数:")
key_corr = df[['export_intensity', 'export_profit_share', 'adoption_ratio', 
               'patent_stock', 'foreign_owned']].corr()
print(key_corr.round(3))
