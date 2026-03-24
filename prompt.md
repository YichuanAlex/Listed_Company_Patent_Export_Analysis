接着上面的任务，目前我们已经得到了合适的 `/Users/jiangzixi/Downloads/上市公司分析/dataset/control_enriched.csv` 数据，请你继续爬取其他你需要的数据字段添加为新列到总表中，在用命令行自动化的读取并检验这些数据内容不缺失且正确之后，接着对其中的缺失数据或为0的数据进行对应字段合理的填充（不允许修改真实爬取到的数据），然后继续下面的实验，并输出对应的论文的表格或图片为标准格式，保证其中的中英文字符能够正确显示，实验要求如下： `/Users/jiangzixi/Downloads/上市公司分析/实验大纲.md` ，
一、研究目标与核心假设

表格

维度 内容

研究主题 国家标准采标程度对企业出口绩效的影响机制

核心因变量 企业出口收入占比（ExportIntensity）、出口利润占比（ExportProfitShare）

核心自变量 行业层面国家标准采标程度（AdoptionRatio）

调节变量 外资身份（ForeignOwned）、专利存量（PatentStock）

数据层级 企业-年份面板数据（2000-2024），匹配行业-年份层面的标准化数据

关键假设：

H1：行业采标程度越高，企业出口收入占比越高（标准促进出口）

H2：采标对出口利润的提升效应强于对收入的影响（质量溢价）

H3：外资企业从采标中获益更多（技术吸收能力调节）

H4：专利存量正向调节采标与出口绩效的关系（创新能力互补）

二、数据收集与处理流程

阶段1：上市公司财务数据（企业层）

表格

步骤 操作内容 输出

1.1 下载2000-2024年CSMAR/ Wind上市公司财务报表附注 原始附注数据

1.2 提取"主营业务分地区情况"表中的国内/国外收入、利润 企业-年份-地区收入表

1.3 计算出口收入占比 ExportIntensity

j,t

​

=

Revenue

total,j,t

​

Revenue

foreign,j,t

​

​

核心因变量1

1.4 计算出口利润占比 ExportProfitShare

j,t

​

=

Profit

total,j,t

​

Profit

foreign,j,t

​

​

核心因变量2

1.5 筛选外资企业标识（股权结构中外资占比>25%或实际控制人外籍） 调节变量ForeignOwned

1.6 合并专利申请量、发明专利、实用新型、专利引用量（CNRDS专利库） 专利指标

阶段2：国家标准采标数据（行业层）

表格

步骤 操作内容 技术实现

2.1 爬取全国标准信息公共服务平台"国家标准公告" Python + requests/Scrapy

2.2 解析每条标准的"采标情况"字段，识别等同采用(IDT)、等效采用(EQV)、修改采用(MOD)、非等效采用(NEQ) 正则匹配关键词

2.3 将中国标准分类号(CCS)映射到国民经济行业分类(GB/T 4754-2017)四位码 构建映射字典

2.4 计算年度行业采标率 AdoptionRatio

l,t

​

=

TotalStandards

l,t

​

∑

k

​

Weight

k,l,t

​

​

按采标类型加权

2.5 X-leader计算：爬取IEC/ISO官网TC委员会→对口国内组织→相关国标→采标情况，合并计算 国际标准化深度指标

采标类型权重建议：

表格

采标类型 权重 说明

等同采用(IDT) 1.0 完全与国际标准一致

等效采用(EQV) 0.8 技术内容等效，编写格式有差异

修改采用(MOD) 0.5 存在技术性差异

非等效采用(NEQ) 0.2 仅保留少量国际标准内容

未采标 0 自主创新标准

阶段3：数据合并

Python

复制

# 合并逻辑示意

merged_data = 上市公司dta \

.merge(行业采标数据, on=['四位码行业', '年份'], how='left') \

.merge(IEC_ISO采标数据, on=['四位码行业', '年份'], how='left') \

.merge(专利数据, on=['企业代码', '年份'], how='left')

三、变量定义与测量

表格

变量类型 变量名 测量方式 数据来源

因变量 ExportIntensity 国外收入/总收入 上市公司财报附注

ExportProfitShare 国外利润/总利润 上市公司财报附注

核心自变量 AdoptionRatio 加权采标率 全国标准信息平台

X_leader IEC/ISO采标深度 ISO/IEC官网+国标平台

控制变量 FirmSize 总资产对数 CSMAR

FirmAge 成立年限 CSMAR

Leverage 资产负债率 CSMAR

ROA 资产收益率 CSMAR

IndustryFE 行业固定效应 四位码行业

YearFE 年份固定效应 2000-2024

调节变量 ForeignOwned 外资虚拟变量 股权结构数据

PatentStock 累计专利申请量对数 CNRDS专利库

InventionRatio 发明专利占比 CNRDS专利库

四、实证模型设计

模型1：基准回归（双向固定效应）

ExportIntensity

j,t

​

=β

0

​

+β

1

​

AdoptionRatio

l,t

​

+γControls

j,t

​

+μ

j

​

+λ

t

​

+ϵ

j,t

​

μ

j

​

：企业固定效应（控制不随时间变化的企业异质性）

λ

t

​

：年份固定效应（控制宏观经济冲击）

模型2：工具变量法（解决内生）

IV选择：行业滞后一期采标率 / 国际标准化组织年度工作计划变化（外生于单个企业）

AdoptionRatio

l,t

​

=π

0

​

+π

1

​

IV

l,t

​

+ϕControls

j,t

​

+μ

j

​

+λ

t

​

+v

j,t

​

模型3：调节效应检验

ExportIntensity

j,t

​

=β

0

​

+β

1

​

AdoptionRatio

l,t

​

+β

2

​

ForeignOwned

j,t

​

+β

3

​

(AdoptionRatio×ForeignOwned)+Controls+FE+ϵ

模型4：专利门槛效应

采用面板门槛模型检验专利存量是否存在"创新门槛"：

ExportIntensity=β

0

​

+β

1

​

AdoptionRatio⋅I(PatentStock≤γ)+β

2

​

AdoptionRatio⋅I(PatentStock>γ)+Controls+ϵ

五、稳健性检验设计

表格

检验类型 具体方法 目的

替换核心变量 使用ExportProfitShare替代ExportIntensity 结果一致性

调整权重 改变采标类型权重（如IDT=1, 其他=0） 测量敏感性

样本调整 剔除2008金融危机、2020疫情期间 异常值影响

行业异质性 分制造业/服务业回归 行业差异

企业规模 按总资产中位数分样本 规模异质性

空间计量 考虑行业空间相关性（Moran's I） 地理溢出

六、技术实现路线图

plain

复制

Week 1-2: 数据爬取与清洗

├── 上市公司财报附注数据提取（Python解析PDF/Excel）

├── 国标平台爬虫开发（Selenium模拟点击）

├── ISO/IEC官网TC委员会数据爬取

└── 数据清洗与初步合并

Week 3-4: 变量构建与描述统计

├── 计算ExportIntensity、ExportProfitShare

├── 构建CCS到国民经济行业分类映射表

├── 计算加权采标率AdoptionRatio与X-leader

├── 面板数据平衡性检验

└── 变量描述统计与相关性分析

Week 5-6: 实证分析

├── 基准回归（双向固定效应）

├── 内生性处理（工具变量2SLS）

├── 调节效应与门槛模型

└── 稳健性检验

Week 7: 结果可视化与论文撰写

├── 绘制采标率时间趋势图（分行业）

├── 出口强度核密度分布对比

├── 回归结果表格（LaTeX格式）

└── 机制分析图（外资×采标交互效应）

七、关键代码模块需求

表格

模块 功能描述 依赖库

crawler_standards.py 爬取国标平台公告 requests, BeautifulSoup, re

mapper_ccs_industry.py CCS代码映射到四位码行业 pandas, fuzzywuzzy

iso_iec_crawler.py 爬取ISO/IEC TC委员会对口信息 selenium, json

calculate_adoption.py 计算加权采标率与X-leader pandas, numpy

merge_panel.py 合并企业-行业-年份面板 pandas, linearmodels

regression_analysis.py 固定效应、IV、门槛模型 linearmodels, statsmodels