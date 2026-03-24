#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上市公司数据清洗脚本
基于对数据字段含义的深入理解，进行专业的数据清洗和预处理
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
import warnings
warnings.filterwarnings('ignore')

class CompanyDataCleaner:
    def __init__(self, input_file, output_file):
        self.input_file = input_file
        self.output_file = output_file
        self.df = None
        self.cleaning_log = []
        
    def log_operation(self, operation, details):
        """记录清洗操作日志"""
        self.cleaning_log.append(f"{operation}: {details}")
        print(f"✓ {operation}: {details}")
        
    def load_data(self):
        """加载原始数据"""
        print("=== 开始数据清洗 ===")
        self.df = pd.read_csv(self.input_file)
        self.log_operation("数据加载", f"成功加载 {self.df.shape[0]} 行 × {self.df.shape[1]} 列数据")
        return self
        
    def handle_missing_values(self):
        """基于字段含义处理缺失值"""
        print("\n=== 处理缺失值 ===")
        
        # 1. 完全缺失的字段 - 删除
        full_missing = [col for col in self.df.columns if self.df[col].isnull().sum() == len(self.df)]
        if full_missing:
            self.df = self.df.drop(columns=full_missing)
            self.log_operation("删除完全缺失字段", f"删除 {len(full_missing)} 个字段: {full_missing}")
        
        # 2. 高缺失率字段(>70%) - 基于业务重要性决定
        high_missing = []
        for col in self.df.columns:
            missing_rate = self.df[col].isnull().sum() / len(self.df)
            if missing_rate > 0.7:
                high_missing.append((col, missing_rate))
        
        # 保留重要财务指标，删除其他高缺失字段
        important_financial = ['Invest2', 'Invest4', 'foreign_profit', 'domestic_profit']
        cols_to_drop = [col for col, rate in high_missing if col not in important_financial]
        
        if cols_to_drop:
            self.df = self.df.drop(columns=cols_to_drop)
            self.log_operation("删除高缺失率字段", f"删除 {len(cols_to_drop)} 个字段: {cols_to_drop}")
        
        # 3. 中等缺失率字段(30%-70%) - 基于字段类型处理
        for col in self.df.columns:
            missing_rate = self.df[col].isnull().sum() / len(self.df)
            if 0.3 <= missing_rate <= 0.7:
                if col in ['foreign_profit', 'domestic_profit', 'Invest2', 'Invest4']:
                    # 财务指标 - 用0填充（保守估计）
                    self.df[col] = self.df[col].fillna(0)
                    self.log_operation("财务指标缺失值处理", f"{col}: 用0填充，缺失率 {missing_rate:.2%}")
                elif 'ratio' in col.lower() or 'rate' in col.lower():
                    # 比率指标 - 用中位数填充
                    median_val = self.df[col].median()
                    self.df[col] = self.df[col].fillna(median_val)
                    self.log_operation("比率指标缺失值处理", f"{col}: 用中位数 {median_val:.4f} 填充，缺失率 {missing_rate:.2%}")
                else:
                    # 其他指标 - 用行业均值填充
                    self.df[col] = self.df.groupby(['Industry', 'year'])[col].transform(
                        lambda x: x.fillna(x.mean()) if x.notna().sum() > 0 else x.fillna(0)
                    )
                    self.log_operation("行业均值缺失值处理", f"{col}: 用行业-年份均值填充，缺失率 {missing_rate:.2%}")
        
        # 4. 低缺失率字段(<30%) - 用合适的方法填充
        for col in self.df.columns:
            missing_rate = self.df[col].isnull().sum() / len(self.df)
            if 0 < missing_rate < 0.3:
                if col in ['Lng', 'Lat']:
                    # 地理坐标 - 用省份均值填充
                    self.df[col] = self.df.groupby('Province')[col].transform(
                        lambda x: x.fillna(x.mean())
                    )
                    self.log_operation("地理坐标缺失值处理", f"{col}: 用省份均值填充，缺失率 {missing_rate:.2%}")
                elif col in ['Size', 'Lev', 'ROA', 'ROE']:
                    # 核心财务指标 - 用行业中位数填充
                    self.df[col] = self.df.groupby(['Industry', 'year'])[col].transform(
                        lambda x: x.fillna(x.median()) if x.notna().sum() > 0 else x.fillna(0)
                    )
                    self.log_operation("核心财务指标缺失值处理", f"{col}: 用行业-年份中位数填充，缺失率 {missing_rate:.2%}")
                else:
                    # 其他字段 - 用中位数或众数填充
                    if self.df[col].dtype in ['int64', 'float64']:
                        self.df[col] = self.df[col].fillna(self.df[col].median())
                        self.log_operation("数值型缺失值处理", f"{col}: 用中位数填充，缺失率 {missing_rate:.2%}")
                    else:
                        mode_val = self.df[col].mode()[0] if len(self.df[col].mode()) > 0 else 'Unknown'
                        self.df[col] = self.df[col].fillna(mode_val)
                        self.log_operation("分类型缺失值处理", f"{col}: 用众数填充，缺失率 {missing_rate:.2%}")
        
        return self
    
    def handle_outliers(self):
        """基于业务逻辑处理异常值"""
        print("\n=== 处理异常值 ===")
        
        # 1. 财务比率异常值处理
        financial_ratios = ['ROA', 'ROE', 'GrossProfit', 'NetProfit', 'Lev', 'Liquid', 'Quick', 'CashRatio']
        
        for col in financial_ratios:
            if col in self.df.columns:
                # 使用IQR方法识别异常值
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                # 根据业务逻辑调整边界
                if col == 'Lev':  # 资产负债率
                    upper_bound = min(upper_bound, 1.0)  # 不超过100%
                    lower_bound = max(lower_bound, 0.0)  # 不低于0%
                elif col in ['ROA', 'ROE', 'GrossProfit', 'NetProfit']:  # 收益率
                    upper_bound = min(upper_bound, 1.0)  # 不超过100%
                    lower_bound = max(lower_bound, -1.0)  # 不低于-100%
                elif col in ['Liquid', 'Quick', 'CashRatio']:  # 偿债能力比率
                    lower_bound = max(lower_bound, 0.0)  # 不低于0
                
                # 替换异常值
                outliers = (self.df[col] < lower_bound) | (self.df[col] > upper_bound)
                if outliers.sum() > 0:
                    # 用边界值替换
                    self.df.loc[self.df[col] < lower_bound, col] = lower_bound
                    self.df.loc[self.df[col] > upper_bound, col] = upper_bound
                    self.log_operation("异常值处理", f"{col}: 处理 {outliers.sum()} 个异常值，范围限制在 [{lower_bound:.4f}, {upper_bound:.4f}]")
        
        # 2. 处理负值问题
        positive_cols = ['Size', 'foreign_revenue', 'domestic_revenue', 'Employee']
        for col in positive_cols:
            if col in self.df.columns:
                negative_count = (self.df[col] < 0).sum()
                if negative_count > 0:
                    # 负值设为缺失，然后用最小正值填充
                    self.df.loc[self.df[col] < 0, col] = np.nan
                    min_positive = self.df[col][self.df[col] > 0].min()
                    self.df[col] = self.df[col].fillna(min_positive)
                    self.log_operation("负值处理", f"{col}: 处理 {negative_count} 个负值，用最小正值 {min_positive:.2f} 填充")
        
        return self
    
    def create_derived_variables(self):
        """基于业务理解创建衍生变量"""
        print("\n=== 创建衍生变量 ===")
        
        # 1. 财务健康度指标
        if all(col in self.df.columns for col in ['ROA', 'ROE', 'Lev', 'Liquid']):
            # 综合财务健康度评分
            self.df['FinancialHealth'] = (
                (self.df['ROA'] > 0.05).astype(int) * 0.3 +  # ROA > 5%
                (self.df['ROE'] > 0.08).astype(int) * 0.3 +  # ROE > 8%
                (self.df['Lev'] < 0.6).astype(int) * 0.2 +   # 负债率 < 60%
                (self.df['Liquid'] > 1.5).astype(int) * 0.2   # 流动比率 > 1.5
            )
            self.log_operation("衍生变量创建", "FinancialHealth: 综合财务健康度评分")
        
        # 2. 公司成熟度
        if 'ListAge1' in self.df.columns:
            self.df['CompanyMaturity'] = pd.cut(
                self.df['ListAge1'], 
                bins=[0, 3, 10, 20, float('inf')], 
                labels=['初创期', '成长期', '成熟期', '衰退期']
            )
            self.log_operation("衍生变量创建", "CompanyMaturity: 公司成熟度分类")
        
        # 3. 国际化程度
        if all(col in self.df.columns for col in ['foreign_revenue', 'domestic_revenue']):
            total_revenue = self.df['foreign_revenue'] + self.df['domestic_revenue']
            self.df['InternationalRatio'] = np.where(
                total_revenue > 0,
                self.df['foreign_revenue'] / total_revenue,
                0
            )
            self.df['InternationalLevel'] = pd.cut(
                self.df['InternationalRatio'],
                bins=[0, 0.1, 0.3, 0.5, 1.0],
                labels=['本土化', '轻度国际化', '中度国际化', '高度国际化']
            )
            self.log_operation("衍生变量创建", "InternationalRatio/Level: 国际化程度指标")
        
        # 4. 创新能力
        if all(col in self.df.columns for col in ['applications', 'invention', 'patent_stock']):
            self.df['InnovationIntensity'] = np.where(
                self.df['Size'] > 0,
                self.df['applications'] / self.df['Size'] * 10000,  # 每亿元资产的专利申请数
                0
            )
            self.df['InventionQuality'] = np.where(
                self.df['applications'] > 0,
                self.df['invention'] / self.df['applications'],
                0
            )
            self.log_operation("衍生变量创建", "InnovationIntensity/InventionQuality: 创新能力指标")
        
        # 5. 市场地位
        if all(col in self.df.columns for col in ['Size', 'Industry', 'year']):
            # 计算行业相对规模
            industry_avg_size = self.df.groupby(['Industry', 'year'])['Size'].transform('mean')
            self.df['RelativeMarketPosition'] = np.where(
                industry_avg_size > 0,
                self.df['Size'] / industry_avg_size,
                1
            )
            self.df['MarketPositionLevel'] = pd.cut(
                self.df['RelativeMarketPosition'],
                bins=[0, 0.5, 1.0, 2.0, float('inf')],
                labels=['小型企业', '中型企业', '大型企业', '龙头企业']
            )
            self.log_operation("衍生变量创建", "RelativeMarketPosition/MarketPositionLevel: 市场地位指标")
        
        return self
    
    def standardize_data(self):
        """数据标准化处理"""
        print("\n=== 数据标准化 ===")
        
        # 1. 对数值型财务指标进行标准化（用于后续分析）
        financial_numeric_cols = [
            'Size', 'Lev', 'ROA', 'ROE', 'GrossProfit', 'NetProfit',
            'Liquid', 'Quick', 'CashRatio', 'Growth', 'AssetGrowth',
            'NetProfitGrowth', 'TobinQ', 'PB', 'BM'
        ]
        
        available_cols = [col for col in financial_numeric_cols if col in self.df.columns]
        
        if available_cols:
            scaler = StandardScaler()
            standardized_data = scaler.fit_transform(self.df[available_cols])
            
            # 创建标准化后的列
            for i, col in enumerate(available_cols):
                self.df[f'{col}_std'] = standardized_data[:, i]
            
            self.log_operation("数据标准化", f"对 {len(available_cols)} 个财务指标进行标准化处理")
        
        # 2. 对分类变量进行编码
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        le_dict = {}
        
        for col in categorical_cols:
            if col not in ['CompanyMaturity', 'InternationalLevel', 'MarketPositionLevel']:  # 跳过已创建的分类变量
                le = LabelEncoder()
                self.df[f'{col}_encoded'] = le.fit_transform(self.df[col].astype(str))
                le_dict[col] = le
                self.log_operation("分类变量编码", f"{col}: 创建编码列 {col}_encoded")
        
        return self
    
    def quality_check(self):
        """数据质量检查"""
        print("\n=== 数据质量检查 ===")
        
        # 1. 检查剩余缺失值
        remaining_missing = self.df.isnull().sum()
        if remaining_missing.sum() > 0:
            missing_cols = remaining_missing[remaining_missing > 0]
            self.log_operation("剩余缺失值检查", f"发现 {len(missing_cols)} 个字段仍有缺失值")
            print("剩余缺失值详情:")
            print(missing_cols.sort_values(ascending=False))
        else:
            self.log_operation("缺失值检查", "所有字段均无缺失值")
        
        # 2. 检查数据一致性
        consistency_checks = []
        
        # 检查财务指标一致性
        if all(col in self.df.columns for col in ['ROA', 'ROE']):
            roa_roe_inconsistent = ((self.df['ROA'] > 0) & (self.df['ROE'] < 0)).sum()
            if roa_roe_inconsistent > 0:
                consistency_checks.append(f"ROA>0但ROE<0的记录: {roa_roe_inconsistent}条")
        
        # 检查偿债能力一致性
        if all(col in self.df.columns for col in ['Liquid', 'Quick']):
            liquid_quick_inconsistent = (self.df['Liquid'] < self.df['Quick']).sum()
            if liquid_quick_inconsistent > 0:
                consistency_checks.append(f"流动比率<速动比率的记录: {liquid_quick_inconsistent}条")
        
        if consistency_checks:
            self.log_operation("一致性检查", "发现数据一致性问题")
            for check in consistency_checks:
                print(f"  - {check}")
        else:
            self.log_operation("一致性检查", "数据一致性良好")
        
        # 3. 检查数据范围
        range_checks = []
        ratio_cols = ['ROA', 'ROE', 'GrossProfit', 'NetProfit', 'Lev']
        for col in ratio_cols:
            if col in self.df.columns:
                if (self.df[col] > 1).sum() > 0:
                    range_checks.append(f"{col} > 1: {(self.df[col] > 1).sum()}条")
                if (self.df[col] < -1).sum() > 0:
                    range_checks.append(f"{col} < -1: {(self.df[col] < -1).sum()}条")
        
        if range_checks:
            self.log_operation("范围检查", "发现数据范围异常")
            for check in range_checks:
                print(f"  - {check}")
        else:
            self.log_operation("范围检查", "数据范围正常")
        
        return self
    
    def save_cleaned_data(self):
        """保存清洗后的数据"""
        print("\n=== 保存清洗结果 ===")
        
        # 保存清洗后的数据
        self.df.to_csv(self.output_file, index=False)
        self.log_operation("数据保存", f"清洗后的数据已保存至: {self.output_file}")
        
        # 保存清洗日志
        log_file = self.output_file.replace('.csv', '_cleaning_log.txt')
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write("=== 数据清洗日志 ===\n")
            f.write(f"原始数据: {self.input_file}\n")
            f.write(f"清洗后数据: {self.output_file}\n")
            f.write(f"清洗时间: {pd.Timestamp.now()}\n")
            f.write(f"原始规模: {self.df.shape[0]} 行 × {self.df.shape[1]} 列\n\n")
            
            f.write("执行的操作:\n")
            for log in self.cleaning_log:
                f.write(f"- {log}\n")
        
        self.log_operation("日志保存", f"清洗日志已保存至: {log_file}")
        
        return self
    
    def run_cleaning(self):
        """执行完整的数据清洗流程"""
        (self.load_data()
         .handle_missing_values()
         .handle_outliers()
         .create_derived_variables()
         .standardize_data()
         .quality_check()
         .save_cleaned_data())
        
        print("\n=== 数据清洗完成 ===")
        print(f"最终数据规模: {self.df.shape[0]} 行 × {self.df.shape[1]} 列")
        print(f"清洗后文件: {self.output_file}")
        
        return self.df

def main():
    """主函数"""
    # 输入输出文件路径
    input_file = '/Users/jiangzixi/Downloads/上市公司分析/dataset/control_enriched.csv'
    output_file = '/Users/jiangzixi/Downloads/上市公司分析/scripts/control_enriched_cleaned.csv'
    
    # 创建清洗器并执行清洗
    cleaner = CompanyDataCleaner(input_file, output_file)
    cleaned_df = cleaner.run_cleaning()
    
    return cleaned_df

if __name__ == "__main__":
    cleaned_data = main()