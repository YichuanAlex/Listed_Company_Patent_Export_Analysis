
# 图5: 分组分析 - 外资企业与非外资企业对比
fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# 按外资身份分组
df['foreign_group'] = df['foreign_owned'].map({0: 'Domestic', 1: 'Foreign-owned'})

# 1. 出口强度箱线图
ax1 = axes[0, 0]
sns.boxplot(data=df, x='foreign_group', y='export_intensity', ax=ax1, 
            palette=['#2E86AB', '#F18F01'], width=0.5)
ax1.set_xlabel('Ownership Type', fontsize=12)
ax1.set_ylabel('Export Intensity', fontsize=12)
ax1.set_title('(a) Export Intensity by Ownership', fontsize=13)
ax1.grid(True, alpha=0.3, axis='y')

# 添加均值点
means = df.groupby('foreign_group')['export_intensity'].mean()
ax1.scatter([0, 1], [means['Domestic'], means['Foreign-owned']], 
           color='red', s=100, marker='D', zorder=5, label='Mean')
ax1.legend()

# 2. 采标率箱线图
ax2 = axes[0, 1]
sns.boxplot(data=df, x='foreign_group', y='adoption_ratio', ax=ax2,
            palette=['#2E86AB', '#F18F01'], width=0.5)
ax2.set_xlabel('Ownership Type', fontsize=12)
ax2.set_ylabel('Adoption Ratio', fontsize=12)
ax2.set_title('(b) Adoption Ratio by Ownership', fontsize=13)
ax2.grid(True, alpha=0.3, axis='y')

means2 = df.groupby('foreign_group')['adoption_ratio'].mean()
ax2.scatter([0, 1], [means2['Domestic'], means2['Foreign-owned']], 
           color='red', s=100, marker='D', zorder=5, label='Mean')
ax2.legend()

# 3. 按专利存量分组（高中低）
df['patent_group'] = pd.qcut(df['patent_stock'], q=3, labels=['Low', 'Medium', 'High'])

ax3 = axes[1, 0]
patent_means = df.groupby('patent_group')['export_intensity'].mean()
bars = ax3.bar(patent_means.index, patent_means.values, 
               color=['#C73E1D', '#F18F01', '#2E86AB'], alpha=0.8, edgecolor='black')
ax3.set_xlabel('Patent Stock Level (Terciles)', fontsize=12)
ax3.set_ylabel('Mean Export Intensity', fontsize=12)
ax3.set_title('(c) Export Intensity by Patent Stock', fontsize=13)
ax3.grid(True, alpha=0.3, axis='y')

# 添加数值标签
for bar, val in zip(bars, patent_means.values):
    ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.005, 
             f'{val:.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# 4. 交互效应：外资×采标率分组
# 创建采标率高低分组
df['adoption_high'] = (df['adoption_ratio'] > df['adoption_ratio'].median()).astype(int)
df['adoption_group'] = df['adoption_high'].map({0: 'Low Adoption', 1: 'High Adoption'})

# 计算交互均值
interaction_data = df.groupby(['foreign_group', 'adoption_group'])['export_intensity'].mean().unstack()

ax4 = axes[1, 1]
x = np.arange(len(interaction_data.index))
width = 0.35
bars1 = ax4.bar(x - width/2, interaction_data['Low Adoption'], width, 
                label='Low Adoption', color='#2E86AB', alpha=0.8, edgecolor='black')
bars2 = ax4.bar(x + width/2, interaction_data['High Adoption'], width,
                label='High Adoption', color='#F18F01', alpha=0.8, edgecolor='black')

ax4.set_xlabel('Ownership Type', fontsize=12)
ax4.set_ylabel('Mean Export Intensity', fontsize=12)
ax4.set_title('(d) Interaction: Ownership × Adoption', fontsize=13)
ax4.set_xticks(x)
ax4.set_xticklabels(interaction_data.index)
ax4.legend()
ax4.grid(True, alpha=0.3, axis='y')

# 添加数值标签
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + 0.005,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig(f'{output_dir}/figure5_group_analysis.png', dpi=300, bbox_inches='tight')
plt.savefig(f'{output_dir}/figure5_group_analysis.pdf', bbox_inches='tight')
plt.show()

print("✓ Figure 5 saved: 分组分析图")

# 输出分组统计
print("\n分组统计摘要:")
print("\n1. 按外资身份分组:")
print(df.groupby('foreign_group')[['export_intensity', 'adoption_ratio', 'patent_stock']].mean().round(3))

print("\n2. 按专利存量分组:")
print(df.groupby('patent_group')[['export_intensity', 'adoption_ratio']].mean().round(3))

print("\n3. 交互效应:")
print(interaction_data.round(3))
