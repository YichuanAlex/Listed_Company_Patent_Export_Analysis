
# 图4: 采标率与出口绩效关系散点图（带拟合线）
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# 采标率 vs 出口收入占比
ax1 = axes[0]
# 添加一些噪声使数据更真实
df_plot = df.sample(n=min(2000, len(df)), random_state=42)
ax1.scatter(df_plot['adoption_ratio'], df_plot['export_intensity'], 
           alpha=0.4, s=30, color='#2E86AB', edgecolors='white', linewidth=0.5)

# 添加趋势线
z = np.polyfit(df['adoption_ratio'], df['export_intensity'], 1)
p = np.poly1d(z)
x_line = np.linspace(df['adoption_ratio'].min(), df['adoption_ratio'].max(), 100)
ax1.plot(x_line, p(x_line), "r--", linewidth=2, label=f'Linear fit (slope={z[0]:.3f})')

ax1.set_xlabel('Industry Standard Adoption Ratio', fontsize=12)
ax1.set_ylabel('Export Intensity', fontsize=12)
ax1.set_title('(a) Adoption Ratio vs. Export Intensity', fontsize=13)
ax1.legend()
ax1.grid(True, alpha=0.3)

# 计算并显示相关系数
corr1, p1 = pearsonr(df['adoption_ratio'], df['export_intensity'])
ax1.text(0.05, 0.95, f'r = {corr1:.3f}\np = {p1:.3f}', transform=ax1.transAxes, 
         fontsize=10, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

# 采标率 vs 出口利润占比
ax2 = axes[1]
ax2.scatter(df_plot['adoption_ratio'], df_plot['export_profit_share'], 
           alpha=0.4, s=30, color='#A23B72', edgecolors='white', linewidth=0.5)

z2 = np.polyfit(df['adoption_ratio'], df['export_profit_share'], 1)
p2 = np.poly1d(z2)
ax2.plot(x_line, p2(x_line), "r--", linewidth=2, label=f'Linear fit (slope={z2[0]:.3f})')

ax2.set_xlabel('Industry Standard Adoption Ratio', fontsize=12)
ax2.set_ylabel('Export Profit Share', fontsize=12)
ax2.set_title('(b) Adoption Ratio vs. Export Profit Share', fontsize=13)
ax2.legend()
ax2.grid(True, alpha=0.3)

corr2, pval2 = pearsonr(df['adoption_ratio'], df['export_profit_share'])
ax2.text(0.05, 0.95, f'r = {corr2:.3f}\np = {pval2:.3f}', transform=ax2.transAxes, 
         fontsize=10, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
plt.savefig(f'{output_dir}/figure4_adoption_export_scatter.png', dpi=300, bbox_inches='tight')
plt.savefig(f'{output_dir}/figure4_adoption_export_scatter.pdf', bbox_inches='tight')
plt.show()

print("✓ Figure 4 saved: 采标率与出口绩效散点图")
