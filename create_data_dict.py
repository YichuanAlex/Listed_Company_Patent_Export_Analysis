import pandas as pd
import numpy as np

# 读取数据
df = pd.read_csv('/Users/jiangzixi/Downloads/上市公司分析/dataset/control_enriched.csv')

# 创建数据字典
data_dict = {
    # 基本信息字段
    'id': '公司唯一标识符',
    'year': '年份',
    'stkcd': '股票代码',
    '股票简称': '股票简称',
    'Province': '省份',
    'City': '城市',
    'Lng': '经度',
    'Lat': '纬度',
    'Ind': '行业代码',
    'Industry': '行业名称',
    
    # 财务指标 - 规模与结构
    'Size': '公司规模（总资产）',
    'Lev': '资产负债率',
    'EM1': '权益乘数1',
    'EM2': '权益乘数2',
    'DER': '债务权益比',
    'DLCR': '长期债务资本比率',
    
    # 盈利能力
    'ROA': '资产回报率',
    'ROE': '净资产收益率',
    'GrossProfit': '毛利率',
    'NetProfit': '净利润率',
    
    # 偿债能力
    'Liquid': '流动比率',
    'Quick': '速动比率',
    'CashRatio': '现金比率',
    'Cashflow': '现金流比率',
    
    # 资产结构
    'REC': '应收账款比率',
    'INV': '存货比率',
    'FIXED': '固定资产比率',
    'Intangible': '无形资产比率',
    'Tangible': '有形资产比率',
    
    # 成长性
    'Growth': '营业收入增长率',
    'AssetGrowth': '总资产增长率',
    'NetProfitGrowth': '净利润增长率',
    'Loss': '是否亏损（1=亏损）',
    
    # 运营效率
    'CTR1': '现金周转率1',
    'CTR2': '现金周转率2',
    'ITR': '存货周转率',
    'CAP': '资本周转率',
    'CMIR': '现金管理效率',
    'RCA': '资本回报率',
    
    # 成本结构
    'FL': '财务杠杆',
    'OL': '经营杠杆',
    'CL': '综合杠杆',
    
    # 市场表现
    '年个股回报率1': '年个股回报率1',
    '年个股回报率2': '年个股回报率2',
    
    # 投资活动
    'Invest1': '投资活动1',
    'Invest2': '投资活动2（缺失率60.88%）',
    'Invest3': '投资活动3',
    'Invest4': '投资活动4（缺失率70.29%）',
    
    # 公司治理
    'Board': '董事会规模',
    'Indep': '独立董事比例',
    'Dual': '两职合一（1=是）',
    'Top1': '第一大股东持股比例',
    'Top3': '前三大股东持股比例',
    'Top5': '前五大股东持股比例',
    'Top10': '前十大股东持股比例',
    'Balance1': '股权制衡度1',
    'Balance2': '股权制衡度2',
    'Balance3': '股权制衡度3',
    'Herfindahl3': '前三大股东赫芬达尔指数',
    'Herfindahl5': '前五大股东赫芬达尔指数',
    'Herfindahl10': '前十大股东赫芬达尔指数',
    'Seperate': '两权分离度',
    
    # 估值指标
    'BM': '账面市值比',
    'PB': '市净率',
    'TobinQ': '托宾Q值',
    
    # 公司年龄
    'ListAge1': '上市年龄1',
    'ListAge2': '上市年龄2',
    'FirmAge1': '公司年龄1',
    'FirmAge2': '公司年龄2',
    
    # 市场特征
    'Dturn': '股票周转率',
    'INST': '机构持股比例',
    'Mshare': '管理层持股比例',
    'Mfee': '管理费用率',
    'ATO': '资产周转率',
    'Occupy': '大股东资金占用',
    
    # 审计特征
    'Big4': '四大审计（1=是）',
    'Opinion': '审计意见',
    'AuditFee': '审计费用',
    
    # 人力资本
    'Employee': '员工数量',
    'Executives': '高管数量',
    'TMTAge': '高管团队平均年龄',
    'Female': '女性高管比例',
    'TMTPay1': '高管薪酬1',
    'TMTPay2': '高管薪酬2',
    'Shares': '高管持股数量',
    'ChairHoldR': '董事长持股比例',
    'CEOHoldR': 'CEO持股比例',
    
    # 产权性质
    'SOE': '国有企业（1=是）',
    
    # 行业分类
    '是否金融业': '是否金融业（1=是）',
    '是否制造业': '是否制造业（1=是）',
    
    # 地区特征
    '市场化程度': '市场化程度',
    '东部地区1': '东部地区1（1=是）',
    '中部地区1': '中部地区1（1=是）',
    '西部地区1': '西部地区1（1=是）',
    '东部地区2': '东部地区2（1=是）',
    '中西部地区2': '中西部地区2（1=是）',
    
    # 高科技行业分类
    '高科技行业1': '高科技行业1（1=是）',
    '高科技行业2': '高科技行业2（1=是）',
    '高科技行业3': '高科技行业3（1=是）',
    '高科技行业4': '高科技行业4（1=是）',
    '高科技行业5': '高科技行业5（1=是）',
    '技术密集型行业': '技术密集型行业（1=是）',
    '资产密集型行业': '资产密集型行业（1=是）',
    '劳动密集型行业': '劳动密集型行业（1=是）',
    
    # 国际化指标
    'foreign_revenue': '国外收入',
    'domestic_revenue': '国内收入',
    'foreign_profit': '国外利润（缺失率45.87%）',
    'domestic_profit': '国内利润（缺失率45.87%）',
    'export_intensity': '出口强度',
    'export_profit_share': '出口利润占比',
    
    # 创新指标
    'applications': '专利申请数量',
    'invention': '发明专利数量',
    'utility': '实用新型专利数量',
    'citations': '专利引用数量',
    'patent_stock': '专利存量',
    'invention_ratio': '发明专利占比（缺失率100%）',
    'adoption_ratio': '技术采用率',
    'x_leader': '技术领导者',
    
    # 插值处理后的变量（缺失值已处理）
    'export_intensity_imputed': '出口强度（插值）',
    'export_profit_share_imputed': '出口利润占比（插值）',
    'adoption_ratio_imputed': '技术采用率（插值）',
    'x_leader_imputed': '技术领导者（插值）',
    'patent_stock_imputed': '专利存量（插值）',
    'applications_imputed': '专利申请数量（插值）',
    'invention_imputed': '发明专利数量（插值）',
    'utility_imputed': '实用新型专利数量（插值）',
    'citations_imputed': '专利引用数量（插值）'
}

# 保存数据字典到文件
with open('/Users/jiangzixi/Downloads/上市公司分析/data_dictionary.txt', 'w', encoding='utf-8') as f:
    f.write('=== 上市公司分析数据集字段字典 ===\n')
    f.write(f'数据集规模: {df.shape[0]} 行 × {df.shape[1]} 列\n\n')
    
    for col, meaning in data_dict.items():
        missing_count = df[col].isnull().sum()
        missing_pct = (missing_count / len(df) * 100)
        dtype = str(df[col].dtype)
        
        f.write(f'{col}:\n')
        f.write(f'  含义: {meaning}\n')
        f.write(f'  数据类型: {dtype}\n')
        f.write(f'  缺失值: {missing_count} ({missing_pct:.2f}%)\n')
        
        # 添加额外信息
        if dtype in ['int64', 'float64']:
            if df[col].nunique() <= 10:  # 分类变量
                unique_vals = df[col].dropna().unique()
                f.write(f'  唯一值: {sorted(unique_vals)}\n')
            else:
                f.write(f'  取值范围: {df[col].min():.2f} - {df[col].max():.2f}\n')
        else:  # 字符串变量
            f.write(f'  唯一值数量: {df[col].nunique()}\n')
        
        f.write('\n')

print('数据字典已保存到: /Users/jiangzixi/Downloads/上市公司分析/data_dictionary.txt')

# 输出关键统计信息
print('\n=== 关键发现 ===')
print(f'1. 数据完整性: 共有{df.shape[1]}个字段，其中{(df.isnull().sum() == 0).sum()}个字段无缺失值')
print(f'2. 高缺失率字段(>40%): {len([col for col in df.columns if (df[col].isnull().sum() / len(df)) > 0.4])}个')
print(f'3. 完全缺失字段: {len([col for col in df.columns if df[col].isnull().sum() == len(df)])}个')
print(f'4. 时间跨度: {df["year"].min()} - {df["year"].max()}年')
print(f'5. 公司数量: {df["stkcd"].nunique()}家')
print(f'6. 行业覆盖: {df["Industry"].nunique()}个行业')