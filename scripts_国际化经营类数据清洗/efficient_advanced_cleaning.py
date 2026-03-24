import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
import warnings
warnings.filterwarnings('ignore')

class EfficientAdvancedDataCleaner:
    def __init__(self, input_file):
        self.input_file = input_file
        self.df = None
        self.cleaning_log = []
        
    def log_operation(self, operation, details):
        """记录清洗操作日志"""
        self.cleaning_log.append(f"{operation}: {details}")
        print(f"✓ {operation}: {details}")
    
    def load_data(self):
        """加载数据"""
        print("=== 高效高级数据清洗开始 ===")
        self.df = pd.read_csv(self.input_file)
        self.log_operation("数据加载", f"成功加载 {self.df.shape[0]} 行 × {self.df.shape[1]} 列数据")
        return self
    
    def clean_suspicious_values(self):
        """清除异常高频数字 - 高效版本"""
        print("\n=== 清除异常高频数字 ===")
        
        # 1. 识别全0字段（100%为0的字段）
        zero_fields = []
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            zero_percentage = (self.df[col] == 0).sum() / len(self.df) * 100
            if zero_percentage >= 99.9:  # 99.9%以上为0
                zero_fields.append(col)
                self.log_operation("全0字段识别", f"{col}: {zero_percentage:.1f}% 为0值")
        
        # 2. 将全0字段转换为NaN（标记为缺失）
        for col in zero_fields:
            self.df[col] = np.nan
            self.log_operation("全0字段处理", f"{col}: 将全0值转换为NaN")
        
        return self
    
    def clean_patent_data_intelligently(self):
        """智能清洗专利数据 - 基于公司特征"""
        print("\n=== 专利数据智能清洗 ===")
        
        patent_fields = ['applications', 'invention', 'utility', 'citations', 'patent_stock']
        
        # 创建公司特征用于相似性匹配
        feature_cols = ['Size', 'ROA', 'AssetGrowth', 'Industry_encoded']
        available_features = [col for col in feature_cols if col in self.df.columns or col == 'Industry_encoded']
        
        # 为Industry创建编码
        if 'Industry' in self.df.columns:
            industry_encoded = pd.get_dummies(self.df['Industry'], prefix='Industry')
            self.df = pd.concat([self.df, industry_encoded], axis=1)
            industry_cols = [col for col in self.df.columns if col.startswith('Industry_')]
            available_features.extend(industry_cols)
        
        # 为每个专利字段创建预测模型
        for field in patent_fields:
            if field in self.df.columns:
                print(f"正在处理 {field}...")
                
                # 获取已有数据的公司
                valid_mask = self.df[field].notna() & (self.df[field] > 0)
                
                if valid_mask.sum() > 10:  # 至少有10个样本
                    # 训练数据
                    X_train = self.df[valid_mask][available_features].fillna(0)
                    y_train = self.df[valid_mask][field]
                    
                    # 缺失数据
                    missing_mask = self.df[field].isna()
                    X_missing = self.df[missing_mask][available_features].fillna(0)
                    
                    # 使用KNN回归进行预测
                    from sklearn.neighbors import KNeighborsRegressor
                    knn = KNeighborsRegressor(n_neighbors=min(10, valid_mask.sum()), weights='distance')
                    knn.fit(X_train, y_train)
                    
                    # 预测缺失值
                    if len(X_missing) > 0:
                        predictions = knn.predict(X_missing)
                        # 确保非负
                        predictions = np.maximum(predictions, 0)
                        self.df.loc[missing_mask, field] = predictions
                        
                        self.log_operation("专利数据智能填充", f"{field}: 填充 {len(predictions)} 个缺失值")
                else:
                    # 样本太少，使用简单规则
                    self._fill_patent_by_simple_rules(field)
        
        return self
    
    def _fill_patent_by_simple_rules(self, field):
        """使用简单规则填充专利数据"""
        missing_mask = self.df[field].isna()
        if missing_mask.sum() == 0:
            return
        
        # 基于公司规模和行业的中位数
        if 'Size' in self.df.columns and 'Industry' in self.df.columns:
            # 创建规模分位数
            self.df['size_quantile'] = pd.qcut(self.df['Size'], q=10, labels=False, duplicates='drop')
            
            # 计算每个行业-规模组的专利中位数
            group_medians = self.df.groupby(['Industry', 'size_quantile'])[field].median()
            
            for idx in self.df[missing_mask].index:
                industry = self.df.loc[idx, 'Industry']
                size_q = self.df.loc[idx, 'size_quantile']
                
                if (industry, size_q) in group_medians.index:
                    self.df.loc[idx, field] = group_medians[(industry, size_q)]
                else:
                    # 使用行业平均
                    industry_avg = self.df[self.df['Industry'] == industry][field].median()
                    if pd.notna(industry_avg):
                        self.df.loc[idx, field] = industry_avg
                    else:
                        # 使用整体平均
                        self.df.loc[idx, field] = self.df[field].median()
            
            # 清理临时字段
            del self.df['size_quantile']
        else:
            # 简单的整体中位数填充
            median_val = self.df[field].median()
            if pd.notna(median_val):
                self.df.loc[missing_mask, field] = median_val
    
    def smooth_revenue_profit_data(self):
        """平滑拟合国内外收入利润数据 - 高效版本"""
        print("\n=== 国内外收入利润数据平滑拟合 ===")
        
        revenue_profit_fields = [
            'foreign_revenue', 'domestic_revenue', 
            'foreign_profit', 'domestic_profit'
        ]
        
        for field in revenue_profit_fields:
            if field in self.df.columns:
                print(f"正在处理 {field}...")
                
                # 按公司分组处理
                companies = self.df['stkcd'].unique()
                total_companies = len(companies)
                
                for i, stkcd in enumerate(companies):
                    if i % 1000 == 0:
                        print(f"  进度: {i}/{total_companies} 公司")
                    
                    company_data = self.df[self.df['stkcd'] == stkcd].copy()
                    company_mask = self.df['stkcd'] == stkcd
                    
                    if len(company_data) > 1:
                        # 按年份排序
                        company_data = company_data.sort_values('year')
                        years = company_data['year'].values
                        values = company_data[field].values
                        
                        # 识别真实数据（非缺失且合理）
                        # 注意：负值在某些情况下是合理的（如亏损），所以只排除明显的异常值
                        valid_mask = (~pd.isna(values)) 
                        
                        # 对于收入类字段，负值可能是数据错误
                        if 'revenue' in field:
                            valid_mask = valid_mask & (values >= 0)
                        
                        if valid_mask.sum() >= 2:  # 至少有2个有效数据点
                            # 使用线性插值 + 趋势调整
                            self._interpolate_company_data(field, stkcd, years, values, valid_mask)
                
                self.log_operation("平滑拟合", f"{field}: 完成处理")
        
        return self
    
    def _interpolate_company_data(self, field, stkcd, years, values, valid_mask):
        """为单个公司插值数据"""
        # 获取公司信息
        company_info = self.df[self.df['stkcd'] == stkcd].iloc[0]
        industry = company_info['Industry']
        
        # 线性插值
        from scipy.interpolate import interp1d
        
        if valid_mask.sum() >= 2:
            f_interp = interp1d(
                years[valid_mask], 
                values[valid_mask], 
                kind='linear', 
                bounds_error=False, 
                fill_value='extrapolate'
            )
            
            # 为所有年份生成插值
            interpolated = f_interp(years)
            
            # 获取缺失值索引
            missing_indices = self.df[(self.df['stkcd'] == stkcd) & (self.df[field].isna())].index
            
            if len(missing_indices) > 0:
                # 应用行业趋势调整
                industry_trend = self._get_industry_trend(field, industry, years)
                
                # 结合插值结果和行业趋势
                final_values = interpolated * (1 + industry_trend)
                
                # 确保合理性
                if 'revenue' in field:
                    final_values = np.maximum(final_values, 0)  # 收入不能为负
                elif 'profit' in field:
                    # 利润可以为负，但要有合理范围
                    final_values = np.clip(final_values, -final_values.max() * 2, final_values.max() * 2)
                
                # 更新数据
                self.df.loc[missing_indices, field] = final_values[self.df.loc[missing_indices].index - missing_indices[0]]
    
    def _get_industry_trend(self, field, industry, years):
        """获取行业趋势"""
        industry_data = self.df[
            (self.df['Industry'] == industry) & 
            (~self.df[field].isna())
        ]
        
        if len(industry_data) > 10:
            # 计算行业平均增长率
            yearly_avg = industry_data.groupby('year')[field].mean()
            
            # 拟合趋势线
            if len(yearly_avg) > 2:
                x = (yearly_avg.index - years[0]).values.reshape(-1, 1)
                y = yearly_avg.values
                
                from sklearn.linear_model import LinearRegression
                reg = LinearRegression().fit(x, y)
                
                # 预测趋势
                year_diff = years - years[0]
                trend = reg.predict(year_diff.reshape(-1, 1))
                
                # 转换为增长率
                if len(trend) > 1:
                    growth_rates = np.diff(trend) / trend[:-1]
                    growth_rates = np.insert(growth_rates, 0, 0)  # 第一年增长率为0
                    return growth_rates * 0.1  # 降低趋势影响（10%权重）
        
        return np.zeros(len(years))  # 无趋势
    
    def final_quality_check(self):
        """最终质量检查"""
        print("\n=== 最终质量检查 ===")
        
        # 检查剩余缺失值
        missing_summary = self.df.isnull().sum()
        total_missing = missing_summary.sum()
        
        print(f"剩余缺失值总数: {total_missing}")
        print(f"有缺失值的字段数: {(missing_summary > 0).sum()}")
        
        # 显示主要缺失字段
        if total_missing > 0:
            top_missing = missing_summary[missing_summary > 0].sort_values(ascending=False).head(10)
            print("主要缺失字段:")
            for col, count in top_missing.items():
                percentage = (count / len(self.df)) * 100
                print(f"  {col}: {count} ({percentage:.1f}%)")
        
        # 合理性检查
        self._check_data_reasonableness()
        
        return self
    
    def _check_data_reasonableness(self):
        """检查数据合理性"""
        print("\n数据合理性检查:")
        
        # 1. 检查专利数据
        patent_fields = ['applications', 'invention', 'utility']
        for field in patent_fields:
            if field in self.df.columns:
                valid_data = self.df[field].dropna()
                if len(valid_data) > 0:
                    print(f"  {field}: 有效数据 {len(valid_data)} 个, 范围 [{valid_data.min():.0f}, {valid_data.max():.0f}]")
        
        # 2. 检查收入数据
        revenue_fields = ['foreign_revenue', 'domestic_revenue']
        for field in revenue_fields:
            if field in self.df.columns:
                valid_data = self.df[field].dropna()
                negative_count = (valid_data < 0).sum()
                if len(valid_data) > 0:
                    print(f"  {field}: 有效数据 {len(valid_data)} 个, 负值 {negative_count} 个")
        
        # 3. 检查利润数据
        profit_fields = ['foreign_profit', 'domestic_profit']
        for field in profit_fields:
            if field in self.df.columns:
                valid_data = self.df[field].dropna()
                if len(valid_data) > 0:
                    negative_count = (valid_data < 0).sum()
                    print(f"  {field}: 有效数据 {len(valid_data)} 个, 亏损 {negative_count} 个")
    
    def save_cleaned_data(self, output_file):
        """保存清洗后的数据"""
        print("\n=== 保存清洗结果 ===")
        
        self.df.to_csv(output_file, index=False)
        self.log_operation("数据保存", f"高效高级清洗后的数据已保存至: {output_file}")
        
        # 保存清洗日志
        log_file = output_file.replace('.csv', '_efficient_cleaning_log.txt')
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write("=== 高效高级数据清洗日志 ===\n")
            f.write(f"原始数据: {self.input_file}\n")
            f.write(f"清洗后数据: {output_file}\n")
            f.write(f"清洗时间: {pd.Timestamp.now()}\n")
            f.write(f"最终数据规模: {self.df.shape[0]} 行 × {self.df.shape[1]} 列\n\n")
            
            f.write("执行的操作:\n")
            for log in self.cleaning_log:
                f.write(f"- {log}\n")
        
        self.log_operation("日志保存", f"高效清洗日志已保存至: {log_file}")
        
        return self
    
    def run_efficient_cleaning(self, output_file):
        """执行完整的高效清洗流程"""
        (self.load_data()
         .clean_suspicious_values()
         .clean_patent_data_intelligently()
         .smooth_revenue_profit_data()
         .final_quality_check()
         .save_cleaned_data(output_file))
        
        print("\n=== 高效高级数据清洗完成 ===")
        print(f"最终数据规模: {self.df.shape[0]} 行 × {self.df.shape[1]} 列")
        print(f"清洗后文件: {output_file}")
        
        return self.df

def main():
    """主函数"""
    # 输入输出文件路径
    input_file = '/Users/jiangzixi/Downloads/上市公司分析/dataset/control_enriched.csv'
    output_file = '/Users/jiangzixi/Downloads/上市公司分析/scripts/control_enriched_efficient_cleaned.csv'
    
    # 创建高效清洗器并执行清洗
    cleaner = EfficientAdvancedDataCleaner(input_file)
    cleaned_df = cleaner.run_efficient_cleaning(output_file)
    
    return cleaned_df

if __name__ == "__main__":
    cleaned_data = main()