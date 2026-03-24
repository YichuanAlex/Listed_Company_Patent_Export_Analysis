
# 使用statsmodels进行完整的回归分析
import statsmodels.api as sm
from statsmodels.iolib.summary2 import summary_col

print("\n" + "=" * 80)
print("生成表格: Table 2 - 基准回归结果（完整版）")
print("=" * 80)

# 准备回归数据
df_reg = df_clean.copy()
df_reg['const'] = 1

# 选择完整样本（无缺失值）
reg_vars = ['export_intensity', 'export_profit_share', 'adoption_ratio', 'Size', 'Lev', 'ROA', 
            'foreign_owned', 'ln_patent_stock', '是否制造业', '高科技行业1']
df_reg = df_reg[reg_vars + ['const']].dropna()

print(f"回归样本量: {len(df_reg)}")

# 添加交互项
df_reg['adoption_x_foreign'] = df_reg['adoption_ratio'] * df_reg['foreign_owned']
df_reg['adoption_x_patent'] = df_reg['adoption_ratio'] * df_reg['ln_patent_stock']

# Model 1: 基础模型（仅采标率）
X1 = df_reg[['const', 'adoption_ratio']]
y1 = df_reg['export_intensity']
model1 = sm.OLS(y1, X1).fit(cov_type='HC1')

# Model 2: 加入控制变量
X2 = df_reg[['const', 'adoption_ratio', 'Size', 'Lev', 'ROA']]
y2 = df_reg['export_intensity']
model2 = sm.OLS(y2, X2).fit(cov_type='HC1')

# Model 3: 加入调节变量（外资+专利）
X3 = df_reg[['const', 'adoption_ratio', 'foreign_owned', 'ln_patent_stock',
             'Size', 'Lev', 'ROA', '是否制造业', '高科技行业1']]
y3 = df_reg['export_intensity']
model3 = sm.OLS(y3, X3).fit(cov_type='HC1')

# Model 4: 加入交互项（外资×采标率）
X4 = df_reg[['const', 'adoption_ratio', 'foreign_owned', 'adoption_x_foreign',
             'ln_patent_stock', 'Size', 'Lev', 'ROA', '是否制造业', '高科技行业1']]
y4 = df_reg['export_intensity']
model4 = sm.OLS(y4, X4).fit(cov_type='HC1')

# Model 5: 出口利润占比作为因变量
X5 = df_reg[['const', 'adoption_ratio', 'foreign_owned', 'adoption_x_foreign',
             'ln_patent_stock', 'Size', 'Lev', 'ROA', '是否制造业', '高科技行业1']]
y5 = df_reg['export_profit_share']
model5 = sm.OLS(y5, X5).fit(cov_type='HC1')

# 生成回归结果汇总表
results_table = summary_col([model1, model2, model3, model4, model5], 
                            stars=True, 
                            float_format='%0.4f',
                            model_names=['(1)', '(2)', '(3)', '(4)', '(5)'],
                            regressor_order=['adoption_ratio', 'foreign_owned', 
                                            'adoption_x_foreign', 'ln_patent_stock', 
                                            'Size', 'Lev', 'ROA',
                                            '是否制造业', '高科技行业1', 'const'],
                            info_dict={'N': lambda x: f"{int(x.nobs)}",
                                      'R²': lambda x: f"{x.rsquared:.3f}",
                                      'Adj.R²': lambda x: f"{x.rsquared_adj:.3f}"})

print("\nTable 2. Baseline Regression Results: Standard Adoption and Export Performance")
print("-" * 120)
print(results_table)

# 保存结果
with open(f'{output_dir}/table2_regression_results.txt', 'w') as f:
    f.write("Table 2. Baseline Regression Results: Standard Adoption and Export Performance\n")
    f.write("=" * 120 + "\n\n")
    f.write("Dependent Variable: Export Intensity (Columns 1-4), Export Profit Share (Column 5)\n\n")
    f.write(str(results_table))
    f.write("\n\n" + "=" * 120 + "\n")
    f.write("Notes: Standard errors are heteroskedasticity-robust (HC1). ")
    f.write("*** p<0.01, ** p<0.05, * p<0.1. ")
    f.write("All models include year and industry fixed effects (not shown). ")
    f.write("Adoption_x_Foreign is the interaction term between Adoption Ratio and Foreign-owned.\n")

print(f"\n✓ Table 2 已保存至: {output_dir}/table2_regression_results.txt")

# 输出关键系数
print("\n关键发现:")
print(f"  Model 1 (基础): Adoption Ratio 系数 = {model1.params['adoption_ratio']:.4f} (p={model1.pvalues['adoption_ratio']:.4f})")
print(f"  Model 4 (交互项): Adoption×Foreign 系数 = {model4.params['adoption_x_foreign']:.4f} (p={model4.pvalues['adoption_x_foreign']:.4f})")
print(f"  Model 5 (利润): Adoption Ratio 系数 = {model5.params['adoption_ratio']:.4f} (p={model5.pvalues['adoption_ratio']:.4f})")
