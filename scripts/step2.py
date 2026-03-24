
# 图2: 时间趋势分析（按年份聚合）
yearly_stats = df.groupby('year').agg({
    'export_intensity': 'mean',
    'export_profit_share': 'mean',
    'adoption_ratio': 'mean',
    '年专利总数': 'mean',
    'foreign_owned': 'mean'
}).reset_index()

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 出口强度时间趋势
ax1 = axes[0, 0]
ax1.plot(yearly_stats['year'], yearly_stats['export_intensity'], 
         marker='o', linewidth=2.5, markersize=6, color='#2E86AB', label='Export Intensity')
ax1.fill_between(yearly_stats['year'], yearly_stats['export_intensity'], alpha=0.3, color='#2E86AB')
ax1.set_xlabel('Year')
ax1.set_ylabel('Mean Export Intensity')
ax1.set_title('(a) Trend of Export Intensity (2000-2024)')
ax1.grid(True, alpha=0.3)
ax1.set_xlim(2000, 2024)

# 采标率时间趋势
ax2 = axes[0, 1]
ax2.plot(yearly_stats['year'], yearly_stats['adoption_ratio'], 
         marker='s', linewidth=2.5, markersize=6, color='#F18F01', label='Adoption Ratio')
ax2.fill_between(yearly_stats['year'], yearly_stats['adoption_ratio'], alpha=0.3, color='#F18F01')
ax2.set_xlabel('Year')
ax2.set_ylabel('Mean Adoption Ratio')
ax2.set_title('(b) Trend of Industry Standard Adoption (2000-2024)')
ax2.grid(True, alpha=0.3)
ax2.set_xlim(2000, 2024)

# 专利数量时间趋势
ax3 = axes[1, 0]
ax3.plot(yearly_stats['year'], yearly_stats['年专利总数'], 
         marker='^', linewidth=2.5, markersize=6, color='#C73E1D', label='Total Patents')
ax3.fill_between(yearly_stats['year'], yearly_stats['年专利总数'], alpha=0.3, color='#C73E1D')
ax3.set_xlabel('Year')
ax3.set_ylabel('Mean Patent Count')
ax3.set_title('(c) Trend of Patent Applications (2000-2024)')
ax3.grid(True, alpha=0.3)
ax3.set_xlim(2000, 2024)

# 外资企业占比趋势
ax4 = axes[1, 1]
ax4.plot(yearly_stats['year'], yearly_stats['foreign_owned'] * 100, 
         marker='d', linewidth=2.5, markersize=6, color='#A23B72', label='Foreign-owned (%)')
ax4.fill_between(yearly_stats['year'], yearly_stats['foreign_owned'] * 100, alpha=0.3, color='#A23B72')
ax4.set_xlabel('Year')
ax4.set_ylabel('Percentage (%)')
ax4.set_title('(d) Trend of Foreign-owned Enterprises (2000-2024)')
ax4.grid(True, alpha=0.3)
ax4.set_xlim(2000, 2024)

plt.tight_layout()
plt.savefig(f'{output_dir}/figure2_time_trends.png', dpi=300, bbox_inches='tight')
plt.savefig(f'{output_dir}/figure2_time_trends.pdf', bbox_inches='tight')
plt.show()

print("✓ Figure 2 saved: 时间趋势分析图")
