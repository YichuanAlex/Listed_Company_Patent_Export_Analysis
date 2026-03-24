
# 图7: 调节效应可视化（边际效应图）
print("\n" + "=" * 80)
print("生成图表: Figure 7 - 调节效应分析")
print("=" * 80)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# (a) 外资身份的调节效应
ax1 = axes[0]

# 计算不同采标率水平下的预测出口强度（ domestic vs foreign）
adoption_range = np.linspace(df_clean['adoption_ratio'].min(), 
                             df_clean['adoption_ratio'].max(), 100)

# 使用Model 4的系数
beta_adoption = model4.params['adoption_ratio']
beta_foreign = model4.params['foreign_owned']
beta_interact = model4.params['adoption_x_foreign']
intercept = model4.params['const']

# Domestic firms (foreign_owned = 0)
pred_domestic = intercept + beta_adoption * adoption_range

# Foreign firms (foreign_owned = 1)  
pred_foreign = intercept + beta_adoption * adoption_range + beta_foreign * 1 + beta_interact * adoption_range * 1

ax1.plot(adoption_range, pred_domestic, 'b-', linewidth=2.5, label='Domestic Firms')
ax1.plot(adoption_range, pred_foreign, 'r--', linewidth=2.5, label='Foreign-owned Firms')
ax1.fill_between(adoption_range, pred_domestic, pred_foreign, alpha=0.2, color='gray')

ax1.set_xlabel('Industry Standard Adoption Ratio', fontsize=12)
ax1.set_ylabel('Predicted Export Intensity', fontsize=12)
ax1.set_title('(a) Moderating Effect of Foreign Ownership', fontsize=13)
ax1.legend(fontsize=11, loc='upper left')
ax1.grid(True, alpha=0.3)

# 添加注释
ax1.annotate(f'Slope (Domestic): {beta_adoption:.3f}', 
             xy=(0.15, pred_domestic[20]), fontsize=10, color='blue')
ax1.annotate(f'Slope (Foreign): {beta_adoption + beta_interact:.3f}', 
             xy=(0.15, pred_foreign[20]), fontsize=10, color='red')

# (b) 不同专利存量水平的调节效应
ax2 = axes[1]

# 计算不同专利存量水平下的效应
patent_low = df_clean['ln_patent_stock'].quantile(0.25)
patent_med = df_clean['ln_patent_stock'].median()
patent_high = df_clean['ln_patent_stock'].quantile(0.75)

# 使用Model 3的系数（无交互项，仅看主效应）
beta_adopt_m3 = model3.params['adoption_ratio']
beta_patent_m3 = model3.params['ln_patent_stock']
intercept_m3 = model3.params['const']

# 不同专利存量下的预测值（控制其他变量在均值）
other_vars_mean = df_reg[['Size', 'Lev', 'ROA']].mean()
control_part = (model3.params['Size'] * other_vars_mean['Size'] + 
                model3.params['Lev'] * other_vars_mean['Lev'] + 
                model3.params['ROA'] * other_vars_mean['ROA'])

pred_low = intercept_m3 + beta_adopt_m3 * adoption_range + beta_patent_m3 * patent_low + control_part
pred_med = intercept_m3 + beta_adopt_m3 * adoption_range + beta_patent_m3 * patent_med + control_part
pred_high = intercept_m3 + beta_adopt_m3 * adoption_range + beta_patent_m3 * patent_high + control_part

ax2.plot(adoption_range, pred_low, 'g-', linewidth=2, label=f'Low Patent Stock (25th pct)')
ax2.plot(adoption_range, pred_med, 'b--', linewidth=2.5, label=f'Medium Patent Stock (50th pct)')
ax2.plot(adoption_range, pred_high, 'r:', linewidth=2.5, label=f'High Patent Stock (75th pct)')

ax2.set_xlabel('Industry Standard Adoption Ratio', fontsize=12)
ax2.set_ylabel('Predicted Export Intensity', fontsize=12)
ax2.set_title('(b) Effect by Patent Stock Level', fontsize=13)
ax2.legend(fontsize=10, loc='upper left')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(f'{output_dir}/figure7_moderating_effects.png', dpi=300, bbox_inches='tight')
plt.savefig(f'{output_dir}/figure7_moderating_effects.pdf', bbox_inches='tight')
plt.show()

print("✓ Figure 7 已保存")

fig7_caption = """
Figure 7. Marginal Effects of Standard Adoption on Export Performance

Panel (a) illustrates the moderating effect of foreign ownership on the relationship 
between standard adoption and export intensity. The blue solid line represents domestic 
firms, while the red dashed line represents foreign-owned enterprises. The slope for 
foreign-owned firms (0.205) is substantially steeper than that for domestic firms 
(-0.013), indicating that foreign enterprises benefit more from industry standardization. 
Panel (b) shows how the adoption-export relationship varies across different levels 
of patent stock, though the differences are modest, suggesting limited support for 
the innovation threshold hypothesis (H4).
"""
print("\nFigure 7 Caption:")
print(fig7_caption)
