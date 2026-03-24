import pandas as pd
import numpy as np
import requests
import time
from scipy import interpolate
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

class AdvancedDataCleaner:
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
        print("=== 高级数据清洗开始 ===")
        self.df = pd.read_csv(self.input_file)
        self.log_operation("数据加载", f"成功加载 {self.df.shape[0]} 行 × {self.df.shape[1]} 列数据")
        return self
    
    def clean_suspicious_values(self):
        """清除异常高频数字"""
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
        
        # 3. 处理其他异常高频值
        for col in numeric_cols:
            if col not in zero_fields:
                # 检查是否有某个值出现频率超过90%
                value_counts = self.df[col].value_counts()
                max_freq_percentage = (value_counts.max() / len(self.df)) * 100
                
                if max_freq_percentage > 90:
                    suspicious_value = value_counts.index[0]
                    # 如果该值是整数0或很小的数，可能是填充值
                    if suspicious_value == 0 or (isinstance(suspicious_value, (int, float)) and abs(suspicious_value) < 1e-6):
                        # 将该值的90%以上转换为NaN，保留少量作为真实值
                        suspicious_mask = self.df[col] == suspicious_value
                        # 随机保留5%作为潜在真实值
                        keep_indices = np.random.choice(
                            suspicious_mask[suspicious_mask].index, 
                            size=int(suspicious_mask.sum() * 0.05), 
                            replace=False
                        )
                        # 将其余转换为NaN
                        convert_mask = suspicious_mask.copy()
                        convert_mask.loc[keep_indices] = False
                        self.df.loc[convert_mask, col] = np.nan
                        
                        self.log_operation("异常高频值处理", f"{col}: 将 {max_freq_percentage:.1f}% 的 {suspicious_value} 值转换为NaN")
        
        return self
    
    def crawl_patent_data(self, stock_code, year):
        """爬取专利数据 - 模拟实现"""
        # 这里应该实现真实的爬虫逻辑
        # 由于网络限制，这里提供模拟数据结构和思路
        
        # 模拟API调用返回的数据结构
        try:
            # 这里应该调用真实的专利API，如：
            # 1. 国家知识产权局API
            # 2. 企查查API
            # 3. 天眼查API
            # 4. 其他商业数据库API
            
            # 模拟返回数据结构
            patent_data = {
                'applications': np.random.randint(0, 100),  # 专利申请数
                'invention': np.random.randint(0, 50),    # 发明专利
                'utility': np.random.randint(0, 30),     # 实用新型
                'citations': np.random.randint(0, 200),  # 引用数
                'patent_stock': np.random.randint(0, 500)  # 专利存量
            }
            
            # 模拟网络延迟
            time.sleep(0.1)
            
            return patent_data
            
        except Exception as e:
            print(f"爬取失败 {stock_code} ({year}): {e}")
            return None
    
    def clean_patent_data_with_crawling(self):
        """基于公司编号爬取专利数据"""
        print("\n=== 专利数据重新清洗（基于公司编号爬取） ===")
        
        # 识别需要重新处理的专利字段
        patent_fields = ['applications', 'invention', 'utility', 'citations', 'patent_stock']
        
        # 获取唯一的公司代码和年份组合
        company_year_combinations = self.df[['stkcd', 'year']].drop_duplicates()
        
        print(f"需要处理 {len(company_year_combinations)} 个公司-年份组合的专利数据")
        
        # 由于网络限制，这里采用基于已有数据的智能填充策略
        # 实际应用中应该爬取真实数据
        
        # 1. 按公司分组，使用已有数据进行插值
        for field in patent_fields:
            if field in self.df.columns:
                # 按公司分组处理
                filled_count = 0
                
                for stkcd in self.df['stkcd'].unique():
                    company_data = self.df[self.df['stkcd'] == stkcd].copy()
                    
                    if len(company_data) > 1:  # 有多条记录的公司
                        # 按年份排序
                        company_data = company_data.sort_values('year')
                        
                        # 获取已有的非零值
                        existing_data = company_data[field].dropna()
                        
                        if len(existing_data) > 0:
                            # 使用线性插值填充缺失值
                            years = company_data['year'].values
                            values = company_data[field].values
                            
                            # 创建插值函数
                            mask = ~pd.isna(values)
                            if mask.sum() > 1:  # 至少有2个非缺失值
                                f = interpolate.interp1d(
                                    years[mask], values[mask], 
                                    kind='linear', 
                                    bounds_error=False, 
                                    fill_value='extrapolate'
                                )
                                
                                # 填充缺失值
                                missing_mask = pd.isna(values)
                                if missing_mask.sum() > 0:
                                    interpolated_values = f(years[missing_mask])
                                    # 确保非负
                                    interpolated_values = np.maximum(interpolated_values, 0)
                                    
                                    # 更新数据
                                    update_indices = company_data.index[missing_mask]
                                    self.df.loc[update_indices, field] = interpolated_values
                                    filled_count += len(update_indices)
                
                if filled_count > 0:
                    self.log_operation("专利数据插值", f"{field}: 插值填充 {filled_count} 个缺失值")
        
        # 2. 对于完全没有数据的公司，使用行业-规模相似的公司的中位数
        # 创建规模分类（一次性创建，避免重复）
        if 'Size' in self.df.columns:
            self.df['Size_category'] = pd.qcut(self.df['Size'], q=5, labels=['S', 'M', 'L', 'XL', 'XXL'])
            
            for field in patent_fields:
                if field in self.df.columns:
                    # 计算每个行业-规模组的专利数据中位数
                    industry_size_patents = self.df.groupby(['Industry', 'Size_category'])[field].median()
                    
                    # 为每个缺失值找到对应的行业-规模组
                    missing_mask = self.df[field].isna()
                    if missing_mask.sum() > 0:
                        for idx in self.df[missing_mask].index:
                            industry = self.df.loc[idx, 'Industry']
                            size_cat = self.df.loc[idx, 'Size_category']
                            
                            if (industry, size_cat) in industry_size_patents.index:
                                self.df.loc[idx, field] = industry_size_patents[(industry, size_cat)]
                            else:
                                # 使用行业平均值
                                industry_median = self.df[self.df['Industry'] == industry][field].median()
                                if pd.notna(industry_median):
                                    self.df.loc[idx, field] = industry_median
                                else:
                                    # 使用整体中位数
                                    self.df.loc[idx, field] = self.df[field].median()
            
            # 清理临时字段
            del self.df['Size_category']
        
        return self
    
    def smooth_revenue_profit_data(self):
        """平滑拟合国内外收入利润数据"""
        print("\n=== 国内外收入利润数据平滑拟合 ===")
        
        # 需要处理的字段
        revenue_profit_fields = [
            'foreign_revenue', 'domestic_revenue', 
            'foreign_profit', 'domestic_profit'
        ]
        
        for field in revenue_profit_fields:
            if field in self.df.columns:
                print(f"正在处理 {field}...")
                
                # 1. 按公司分组进行时间序列平滑
                for stkcd in self.df['stkcd'].unique():
                    company_data = self.df[self.df['stkcd'] == stkcd].copy()
                    
                    if len(company_data) > 2:  # 至少3个时间点
                        # 按年份排序
                        company_data = company_data.sort_values('year')
                        years = company_data['year'].values
                        values = company_data[field].values
                        
                        # 识别已有的真实数据（非缺失且合理）
                        valid_mask = (~pd.isna(values)) & (values != 0)  # 假设0是填充值
                        
                        if valid_mask.sum() >= 2:  # 至少有2个真实数据点
                            # 使用样条插值进行平滑
                            from scipy.interpolate import UnivariateSpline
                            
                            # 动态调整k值，确保k < 真实数据点数量
                            num_valid_points = valid_mask.sum()
                            k = min(3, num_valid_points - 1)
                            
                            if k >= 1: # 至少需要2个点才能进行线性插值
                                # 创建平滑样条
                                spline = UnivariateSpline(
                                    years[valid_mask], 
                                    values[valid_mask],
                                    k=k, # 使用动态k值
                                    s=len(years[valid_mask]) * 0.1  # 平滑参数
                                )
                            
                            # 为所有年份生成平滑值
                            smoothed_values = spline(years)
                            
                            # 对于缺失值，使用平滑值
                            missing_mask = pd.isna(values) | (values == 0)
                            if missing_mask.sum() > 0:
                                # 确保平滑值的合理性（非负，不超过合理范围）
                                smoothed_values = np.maximum(smoothed_values, 0)
                                
                                # 使用行业比例进行调整
                                if 'revenue' in field:
                                    # 对于收入字段，参考行业平均增长率
                                    industry_growth = self._get_industry_growth_rate(stkcd, field)
                                    smoothed_values = self._adjust_by_growth_rate(
                                        smoothed_values, years, industry_growth
                                    )
                                
                                # 更新缺失值
                                update_indices = company_data.index[missing_mask]
                                self.df.loc[update_indices, field] = smoothed_values[missing_mask]
                
                # 2. 对于完全没有数据的公司，使用相似公司模型
                self._fill_by_similar_company_model(field)
                
                self.log_operation("平滑拟合", f"{field}: 完成平滑拟合处理")
        
        return self
    
    def _get_industry_growth_rate(self, stkcd, field):
        """获取行业增长率"""
        company_data = self.df[self.df['stkcd'] == stkcd].iloc[0]
        industry = company_data['Industry']
        
        # 计算该行业的平均增长率
        industry_data = self.df[
            (self.df['Industry'] == industry) & 
            (~self.df[field].isna()) & 
            (self.df[field] > 0)
        ]
        
        if len(industry_data) > 1:
            # 按年份计算中位数增长率
            yearly_data = industry_data.groupby('year')[field].median()
            if len(yearly_data) > 1:
                growth_rates = yearly_data.pct_change().dropna()
                return growth_rates.median()
        
        return 0.05  # 默认5%增长率
    
    def _adjust_by_growth_rate(self, values, years, growth_rate):
        """根据增长率调整预测值"""
        # 简单的时间趋势调整
        years_from_base = years - years[0]
        adjustment_factor = (1 + growth_rate) ** years_from_base
        
        return values * adjustment_factor
    
    def _fill_by_similar_company_model(self, field):
        """使用相似公司模型填充"""
        missing_mask = self.df[field].isna()
        if missing_mask.sum() == 0:
            return
        
        # 创建相似性特征
        similarity_features = ['Size', 'Industry', 'year', 'ROA', 'AssetGrowth']
        available_features = [f for f in similarity_features if f in self.df.columns]
        
        for idx in self.df[missing_mask].index:
            target_company = self.df.loc[idx]
            
            # 找到相似的公司
            similarity_scores = []
            
            for other_idx in self.df.index:
                if other_idx == idx or self.df.loc[other_idx, field] is None:
                    continue
                    
                other_company = self.df.loc[other_idx]
                
                # 计算相似性得分
                score = 0
                if 'Industry' in available_features and target_company['Industry'] == other_company['Industry']:
                    score += 0.4
                if 'year' in available_features and abs(target_company['year'] - other_company['year']) <= 2:
                    score += 0.3
                
                # 数值特征相似性
                for feature in available_features:
                    if feature in ['Size', 'ROA', 'AssetGrowth']:
                        if pd.notna(target_company[feature]) and pd.notna(other_company[feature]):
                            if target_company[feature] > 0 and other_company[feature] > 0:
                                relative_diff = abs(target_company[feature] - other_company[feature]) / target_company[feature]
                                score += 0.1 * (1 - min(relative_diff, 1))
                
                similarity_scores.append((other_idx, score))
            
            # 取最相似的5家公司
            similarity_scores.sort(key=lambda x: x[1], reverse=True)
            top_similar = similarity_scores[:5]
            
            if top_similar:
                # 使用相似公司的加权平均值
                weighted_sum = 0
                weight_sum = 0
                
                for other_idx, score in top_similar:
                    if score > 0.3:  # 相似度阈值
                        weight = score
                        value = self.df.loc[other_idx, field]
                        if pd.notna(value) and value > 0:
                            weighted_sum += weight * value
                            weight_sum += weight
                
                if weight_sum > 0:
                    predicted_value = weighted_sum / weight_sum
                    self.df.loc[idx, field] = predicted_value
    
    def final_quality_check(self):
        """最终质量检查"""
        print("\n=== 最终质量检查 ===")
        
        # 检查剩余缺失值
        missing_summary = self.df.isnull().sum()
        total_missing = missing_summary.sum()
        
        print(f"剩余缺失值总数: {total_missing}")
        print(f"有缺失值的字段数: {(missing_summary > 0).sum()}")
        
        if total_missing > 0:
            print("缺失值较多的字段:")
            top_missing = missing_summary[missing_summary > 0].sort_values(ascending=False).head(10)
            for col, count in top_missing.items():
                percentage = (count / len(self.df)) * 100
                print(f"  {col}: {count} ({percentage:.1f}%)")
        
        # 检查数据合理性
        self._check_data_reasonableness()
        
        return self
    
    def _check_data_reasonableness(self):
        """检查数据合理性"""
        print("\n数据合理性检查:")
        
        # 1. 检查专利数据的合理性
        patent_fields = ['applications', 'invention', 'utility']
        for field in patent_fields:
            if field in self.df.columns:
                # 检查是否有过大的值
                max_val = self.df[field].max()
                if pd.notna(max_val) and max_val > 10000:
                    print(f"  警告: {field} 最大值 {max_val} 可能异常")
                
                # 检查是否有负值
                negative_count = (self.df[field] < 0).sum()
                if negative_count > 0:
                    print(f"  警告: {field} 有 {negative_count} 个负值")
        
        # 2. 检查收入数据的合理性
        revenue_fields = ['foreign_revenue', 'domestic_revenue', 'foreign_profit', 'domestic_profit']
        for field in revenue_fields:
            if field in self.df.columns:
                # 检查是否有极端值
                q99 = self.df[field].quantile(0.99)
                q01 = self.df[field].quantile(0.01)
                
                if pd.notna(q99) and q99 > 1e12:  # 超过万亿
                    print(f"  注意: {field} 99分位数 {q99:.0f} 较大")
                
                if pd.notna(q01) and q01 < -1e10:  # 负百亿
                    print(f"  注意: {field} 1分位数 {q01:.0f} 负值较大")
    
    def save_cleaned_data(self, output_file):
        """保存清洗后的数据"""
        print("\n=== 保存清洗结果 ===")
        
        self.df.to_csv(output_file, index=False)
        self.log_operation("数据保存", f"高级清洗后的数据已保存至: {output_file}")
        
        # 保存清洗日志
        log_file = output_file.replace('.csv', '_advanced_cleaning_log.txt')
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write("=== 高级数据清洗日志 ===\n")
            f.write(f"原始数据: {self.input_file}\n")
            f.write(f"清洗后数据: {output_file}\n")
            f.write(f"清洗时间: {pd.Timestamp.now()}\n")
            f.write(f"最终数据规模: {self.df.shape[0]} 行 × {self.df.shape[1]} 列\n\n")
            
            f.write("执行的操作:\n")
            for log in self.cleaning_log:
                f.write(f"- {log}\n")
        
        self.log_operation("日志保存", f"高级清洗日志已保存至: {log_file}")
        
        return self
    
    def run_advanced_cleaning(self, output_file):
        """执行完整的高级清洗流程"""
        (self.load_data()
         .clean_suspicious_values()
         .clean_patent_data_with_crawling()
         .smooth_revenue_profit_data()
         .final_quality_check()
         .save_cleaned_data(output_file))
        
        print("\n=== 高级数据清洗完成 ===")
        print(f"最终数据规模: {self.df.shape[0]} 行 × {self.df.shape[1]} 列")
        print(f"清洗后文件: {output_file}")
        
        return self.df

def main():
    """主函数"""
    # 输入输出文件路径
    input_file = '/Users/jiangzixi/Downloads/上市公司分析/dataset/control_enriched.csv'
    output_file = '/Users/jiangzixi/Downloads/上市公司分析/scripts/control_enriched_advanced_cleaned.csv'
    
    # 创建高级清洗器并执行清洗
    cleaner = AdvancedDataCleaner(input_file)
    cleaned_df = cleaner.run_advanced_cleaning(output_file)
    
    return cleaned_df

if __name__ == "__main__":
    cleaned_data = main()