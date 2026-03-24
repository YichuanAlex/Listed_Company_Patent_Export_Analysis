# Listed Company Patent-Export Analysis | 上市公司专利与出口绩效分析

<div align="center">

**Economics Research Project | 经济学研究项目**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Research](https://img.shields.io/badge/Research-Econometrics%20%26%20Trade-green.svg)]()

**Author | 作者**: YichuanAlex (Zixi Jiang)  
**Email | 邮箱**: jiangzixi1527435659@gmail.com  
**Last Updated | 最后更新**: 2026-03-24

</div>

---

## Overview | 项目概述

**English:**  
This econometric research project investigates the impact of national standard adoption on corporate export performance using panel data from Chinese listed companies (2000-2024). The study employs fixed-effects regression models to examine how industry-level standardization affects firm-level export intensity and profit margins.

**中文:**  
本计量经济学研究项目使用中国上市公司（2000-2024 年）面板数据调查国家标准采纳对企业出口绩效的影响。研究采用固定效应回归模型检验行业层面标准化如何影响企业层面出口强度和利润率。

---

## Research Objectives | 研究目标

**English:**
1. Analyze the relationship between standard adoption and export performance
2. Examine heterogeneous effects across firm types (foreign-owned vs. domestic)
3. Investigate the moderating role of innovation capability (patent stock)
4. Provide policy recommendations for standardization strategy

**中文:**
1. 分析标准采纳与出口绩效之间的关系
2. 检验不同类型企业（外资与内资）的异质性效应
3. 调查创新能力（专利存量）的调节作用
4. 为标准化战略提供政策建议

---

## Methodology | 研究方法

**English:**
- **Data**: Panel data of listed companies (2000-2024)
- **Model**: Fixed-effects regression with firm and year fixed effects
- **Variables**: Export intensity, standard adoption rate, patent stock, foreign ownership
- **Estimation**: OLS with robust standard errors clustered at firm level

**中文:**
- **数据**: 上市公司面板数据（2000-2024 年）
- **模型**: 具有企业和年份固定效应的固定效应回归
- **变量**: 出口强度、标准采纳率、专利存量、外资所有权
- **估计**: 具有企业层面聚类稳健标准误的 OLS

---

## Project Structure | 项目结构

```
上市公司分析/
│
├── dataset_专利数据/                       # Patent-enriched dataset | 专利增强数据集
├── dataset_国际化经营类/                   # Internationalization data | 国际化数据
│   ├── panel_merged.csv                   # Merged panel data | 合并面板数据
│   ├── control_enriched.csv               # Control variables | 控制变量
│   └── regression_results.txt             # Regression outputs | 回归结果
│
├── scripts/                               # Analysis scripts | 分析脚本
│   ├── step1.py - step9.py                # Sequential analysis | 顺序分析
│   └── 数据清洗.py                        # Data cleaning | 数据清洗
│
└── output/                                # Results | 结果
    ├── step1 核心变量分布图.png            # Variable distributions | 变量分布
    ├── step4 采标率与出口绩效散点图.png     # Scatter plots | 散点图
    ├── step7 基准回归结果.md              # Baseline regression | 基准回归
    └── figure.pptx                        # Presentation slides | 演示幻灯片
```

---

## Key Findings | 主要发现

**English:**
1. Standard adoption positively affects export intensity
2. Foreign-owned firms benefit more from standardization
3. Patent stock complements standard adoption effects
4. Heterogeneous effects across industries and time periods

**中文:**
1. 标准采纳对出口强度有正向影响
2. 外资企业从标准化中获益更多
3. 专利存量补充标准采纳效应
4. 跨行业和时间段存在异质性效应

---

## Installation and Usage | 安装与使用

**English:**
```bash
# Install dependencies
pip install pandas numpy statsmodels matplotlib seaborn

# Run analysis
cd scripts
python step1.py
```

**中文:**
```bash
# 安装依赖
pip install pandas numpy statsmodels matplotlib seaborn

# 运行分析
cd scripts
python step1.py
```

---

## License | 许可证

**English:**
MIT License

**中文:**
MIT 许可证

---

## Contact | 联系方式

**English:**
- **Author**: Zixi Jiang
- **Email**: jiangzixi1527435659@gmail.com
- **GitHub**: https://github.com/YichuanAlex

**中文:**
- **作者**: 江子曦
- **邮箱**: jiangzixi1527435659@gmail.com
- **GitHub**: https://github.com/YichuanAlex

---

## Keywords | 关键词

**English:**  
Standardization, Export Performance, Panel Data, Fixed Effects, Listed Companies, Innovation, International Trade

**中文:**  
标准化、出口绩效、面板数据、固定效应、上市公司、创新、国际贸易

---

<div align="center">

**Thank you for your interest in this research!**  
**感谢您对本研究的关注!**

</div>
