from pathlib import Path
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from src.utils.paths import dataset_dir


def set_cn_font():
    prefs = ["SimHei", "Noto Sans CJK SC", "PingFang SC", "Hiragino Sans GB", "Heiti SC", "Microsoft YaHei"]
    avail = set(f.name for f in matplotlib.font_manager.fontManager.ttflist)
    chosen = None
    for f in prefs:
        if f in avail:
            chosen = f
            break
    if chosen:
        plt.rcParams["font.sans-serif"] = [chosen]
    plt.rcParams["axes.unicode_minus"] = False


def ensure_out_dirs():
    fig_dir = dataset_dir() / "figures"
    tab_dir = dataset_dir() / "tables"
    fig_dir.mkdir(parents=True, exist_ok=True)
    tab_dir.mkdir(parents=True, exist_ok=True)
    return fig_dir, tab_dir


def plot_adoption_trend():
    set_cn_font()
    fig_dir, _ = ensure_out_dirs()
    p = dataset_dir() / "adoption_by_industry_year.csv"
    if not p.exists():
        return None
    df = pd.read_csv(p)
    if df.empty:
        return None
    g = df.groupby("industry4")["adoption_ratio"].mean().sort_values(ascending=False)
    top = g.head(10).index.tolist()
    sub = df[df["industry4"].isin(top)]
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=sub, x="year", y="adoption_ratio", hue="industry4", marker="o")
    plt.xlabel("年份")
    plt.ylabel("加权采标率")
    plt.title("行业采标率时间趋势（Top10行业）")
    plt.legend(title="四位码行业", ncol=2, fontsize=9)
    out = fig_dir / "adoption_trend_top10.png"
    plt.tight_layout()
    plt.savefig(out, dpi=300)
    plt.close()
    return out


def plot_export_intensity_kde():
    set_cn_font()
    fig_dir, _ = ensure_out_dirs()
    p = dataset_dir() / "panel_merged.csv"
    if not p.exists():
        return None
    df = pd.read_csv(p)
    y = None
    if "export_intensity" in df.columns:
        y = df["export_intensity"].dropna()
    elif "ExportIntensity" in df.columns:
        y = df["ExportIntensity"].dropna()
    if y is None or y.empty:
        return None
    plt.figure(figsize=(8, 5))
    sns.kdeplot(y, fill=True, linewidth=1.2)
    plt.xlabel("出口收入占比")
    plt.ylabel("核密度")
    plt.title("出口收入占比分布")
    out = fig_dir / "export_intensity_kde.png"
    plt.tight_layout()
    plt.savefig(out, dpi=300)
    plt.close()
    return out


def table_regression_to_latex():
    _, tab_dir = ensure_out_dirs()
    p = dataset_dir() / "regression_coefficients.csv"
    if not p.exists():
        panel = dataset_dir() / "panel_merged.csv"
        if panel.exists():
            df = pd.read_csv(panel)
            cols = []
            for c in ["export_intensity", "adoption_ratio", "Size", "FirmAge2", "Lev", "ROA"]:
                if c in df.columns:
                    cols.append(c)
            if cols:
                stat = df[cols].describe().T
                stat = stat.rename(columns={"count": "样本数", "mean": "均值", "std": "标准差", "min": "最小值", "25%": "分位25%", "50%": "中位数", "75%": "分位75%", "max": "最大值"})
                stat.index.name = "变量"
                latex = stat.to_latex(caption="描述性统计", label="tab:desc", float_format="%.4f", bold_rows=False, escape=False, longtable=False, index=True, header=True)
                out = tab_dir / "desc_stats.tex"
                out.write_text(latex)
        return None
    df = pd.read_csv(p)
    df = df.rename(columns={"term": "变量", "coef": "系数", "std_err": "标准误", "p_value": "P值"})
    df["显著性"] = df["P值"].apply(lambda v: "***" if v < 0.01 else ("**" if v < 0.05 else ("*" if v < 0.1 else "")))
    cols = ["变量", "系数", "标准误", "P值", "显著性"]
    df = df[cols]
    latex = df.to_latex(index=False, caption="基准回归结果（双向固定效应）", label="tab:baseline", longtable=False, escape=False, float_format="%.4f", bold_rows=False)
    out = tab_dir / "regression_baseline.tex"
    out.write_text(latex)
    return out


def table_regression_profit_to_latex():
    _, tab_dir = ensure_out_dirs()
    p = dataset_dir() / "regression_coefficients_profit.csv"
    if not p.exists():
        return None
    df = pd.read_csv(p)
    df = df.rename(columns={"term": "变量", "coef": "系数", "std_err": "标准误", "p_value": "P值"})
    df["显著性"] = df["P值"].apply(lambda v: "***" if v < 0.01 else ("**" if v < 0.05 else ("*" if v < 0.1 else "")))
    cols = ["变量", "系数", "标准误", "P值", "显著性"]
    df = df[cols]
    latex = df.to_latex(index=False, caption="稳健性：以出口利润占比为因变量", label="tab:profit", longtable=False, escape=False, float_format="%.4f", bold_rows=False)
    out = tab_dir / "regression_profit.tex"
    out.write_text(latex)
    return out


def generate_all():
    plot_adoption_trend()
    plot_export_intensity_kde()
    table_regression_to_latex()
    table_regression_profit_to_latex()
    return True


if __name__ == "__main__":
    generate_all()
