
# 图1: 核心变量描述性统计与分布
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# 出口收入占比分布
ax1 = axes[0, 0]
ax1.hist(df['export_intensity'], bins=50, color='#2E86AB', alpha=0.7, edgecolor='black', linewidth=0.5)
ax1.axvline(df['export_intensity'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["export_intensity"].mean():.3f}')
ax1.set_xlabel('Export Intensity (Foreign Revenue / Total Revenue)')
ax1.set_ylabel('Frequency')
ax1.set_title('(a) Distribution of Export Intensity')
ax1.legend()
ax1.grid(True, alpha=0.3)

# 出口利润占比分布
ax2 = axes[0, 1]
ax2.hist(df['export_profit_share'], bins=50, color='#A23B72', alpha=0.7, edgecolor='black', linewidth=0.5)
ax2.axvline(df['export_profit_share'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["export_profit_share"].mean():.3f}')
ax2.set_xlabel('Export Profit Share (Foreign Profit / Total Profit)')
ax2.set_ylabel('Frequency')
ax2.set_title('(b) Distribution of Export Profit Share')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 采标率分布
ax3 = axes[1, 0]
ax3.hist(df['adoption_ratio'], bins=50, color='#F18F01', alpha=0.7, edgecolor='black', linewidth=0.5)
ax3.axvline(df['adoption_ratio'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["adoption_ratio"].mean():.3f}')
ax3.set_xlabel('Standard Adoption Ratio (Weighted)')
ax3.set_ylabel('Frequency')
ax3.set_title('(c) Distribution of Industry Standard Adoption Ratio')
ax3.legend()
ax3.grid(True, alpha=0.3)

# 专利存量分布（对数）
ax4 = axes[1, 1]
ax4.hist(np.log(df['patent_stock'] + 1), bins=50, color='#C73E1D', alpha=0.7, edgecolor='black', linewidth=0.5)
ax4.axvline(np.log(df['patent_stock'] + 1).mean(), color='red', linestyle='--', linewidth=2, 
            label=f'Mean: {np.log(df["patent_stock"] + 1).mean():.2f}')
ax4.set_xlabel('Log Patent Stock (ln)')
ax4.set_ylabel('Frequency')
ax4.set_title('(d) Distribution of Patent Stock')
ax4.legend()
ax4.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(f'{output_dir}/figure1_variable_distributions.png', dpi=300, bbox_inches='tight')
plt.savefig(f'{output_dir}/figure1_variable_distributions.pdf', bbox_inches='tight')
plt.show()

print("✓ Figure 1 saved: 核心变量分布图")
