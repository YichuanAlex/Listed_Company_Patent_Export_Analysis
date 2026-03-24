from pathlib import Path
import pandas as pd
from src.utils.io import load_control_df_strict
from src.utils.paths import dataset_dir
from src.sources.tushare_exports import fetch_export_by_firm_year_tushare
from src.sources.akshare_exports import fetch_export_by_firm_year
from src.pipeline.impute import impute_columns


ENRICH_PATH = dataset_dir() / "control_enriched.csv"


def _load_existing_enriched():
    if ENRICH_PATH.exists():
        try:
            df = pd.read_csv(ENRICH_PATH, low_memory=False)
            if "stkcd" in df.columns:
                df["stkcd"] = df["stkcd"].astype(str).str.zfill(6)
            if "year" in df.columns:
                df["year"] = df["year"].astype(int)
            return df
        except Exception:
            pass
    return None


def _ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
    cols = [
        "foreign_revenue",
        "domestic_revenue",
        "foreign_profit",
        "domestic_profit",
        "export_intensity",
        "export_profit_share",
        "applications",
        "invention",
        "utility",
        "citations",
        "patent_stock",
        "invention_ratio",
        "adoption_ratio",
        "x_leader",
    ]
    for c in cols:
        if c not in df.columns:
            df[c] = pd.NA
    return df


def enrich_control_table():
    base = load_control_df_strict()
    base["stkcd"] = base["stkcd"].astype(str).str.zfill(6)
    base["year"] = base["year"].astype(int)
    enr = _load_existing_enriched()
    if enr is None:
        enr = base.copy()
    else:
        common = [c for c in base.columns if c in enr.columns]
        if len(common) < len(base.columns):
            for c in base.columns:
                if c not in enr.columns:
                    enr[c] = base[c]
    enr = _ensure_columns(enr)
    patents_path = dataset_dir() / "patents_by_firm_year.csv"
    if patents_path.exists():
        try:
            pat = pd.read_csv(patents_path)
            pat["stkcd"] = pat["stkcd"].astype(str).str.zfill(6)
            pat["year"] = pat["year"].astype(int)
            enr = enr.merge(
                pat[
                    [
                        "stkcd",
                        "year",
                        "applications",
                        "invention",
                        "utility",
                        "citations",
                        "patent_stock",
                        "invention_ratio",
                    ]
                ],
                on=["stkcd", "year"],
                how="left",
                suffixes=("", "_pat"),
            )
            for c in ["applications", "invention", "utility", "citations", "patent_stock", "invention_ratio"]:
                if f"{c}_pat" in enr.columns:
                    enr[c] = enr[c].combine_first(enr[f"{c}_pat"])
                    enr = enr.drop(columns=[f"{c}_pat"])
        except Exception:
            pass
    adopt_path = dataset_dir() / "adoption_by_industry_year.csv"
    if adopt_path.exists():
        try:
            ad = pd.read_csv(adopt_path)
            ad["year"] = ad["year"].astype(int)
            if "Ind" in enr.columns:
                ad = ad.rename(columns={"industry4": "Ind"})
                ad["Ind"] = ad["Ind"].astype(str)
                enr["Ind"] = enr["Ind"].astype(str)
                enr = enr.merge(ad[["Ind", "year", "adoption_ratio"]], on=["Ind", "year"], how="left", suffixes=("", "_ad"))
            elif "Industry" in enr.columns:
                ad = ad.rename(columns={"industry4": "Industry"})
                ad["Industry"] = ad["Industry"].astype(str)
                enr["Industry"] = enr["Industry"].astype(str)
                enr = enr.merge(ad[["Industry", "year", "adoption_ratio"]], on=["Industry", "year"], how="left", suffixes=("", "_ad"))
        except Exception:
            pass
    xlead_path = dataset_dir() / "x_leader_by_industry_year.csv"
    if xlead_path.exists():
        try:
            xl = pd.read_csv(xlead_path)
            xl["year"] = xl["year"].astype(int)
            if "Ind" in enr.columns:
                xl = xl.rename(columns={"industry4": "Ind"})
                xl["Ind"] = xl["Ind"].astype(str)
                enr["Ind"] = enr["Ind"].astype(str)
                enr = enr.merge(xl[["Ind", "year", "x_leader"]], on=["Ind", "year"], how="left", suffixes=("", "_xl"))
            elif "Industry" in enr.columns:
                xl = xl.rename(columns={"industry4": "Industry"})
                xl["Industry"] = xl["Industry"].astype(str)
                enr["Industry"] = enr["Industry"].astype(str)
                enr = enr.merge(xl[["Industry", "year", "x_leader"]], on=["Industry", "year"], how="left", suffixes=("", "_xl"))
        except Exception:
            pass
    existing_pairs = set()
    for _, r in enr.iterrows():
        existing_pairs.add((str(r.get("stkcd", "")).zfill(6), int(r.get("year"))))
    grouped = enr.groupby("stkcd")
    for stkcd, sub in grouped:
        need_calc = False
        changed = False
        for _, r in sub.iterrows():
            if pd.isna(r.get("export_intensity")):
                need_calc = True
                break
        if not need_calc:
            continue
        dft = fetch_export_by_firm_year_tushare(stkcd)
        if dft is None or dft.empty:
            dft = fetch_export_by_firm_year(stkcd)
        if dft is None or dft.empty:
            continue
        for _, row in dft.iterrows():
            y = int(row["year"])
            key = (stkcd, y)
            mask = (enr["stkcd"] == stkcd) & (enr["year"] == y)
            if not mask.any():
                continue
            if pd.notna(enr.loc[mask, "export_intensity"]).any():
                print(f"{y}年 {stkcd} 已存在出口指标, 跳过")
                continue
            enr.loc[mask, "foreign_revenue"] = float(row.get("foreign_revenue", 0) or 0)
            enr.loc[mask, "domestic_revenue"] = float(row.get("domestic_revenue", 0) or 0)
            enr.loc[mask, "foreign_profit"] = float(row.get("foreign_profit", 0) or 0)
            enr.loc[mask, "domestic_profit"] = float(row.get("domestic_profit", 0) or 0)
            enr.loc[mask, "export_intensity"] = float(row.get("export_intensity", 0) or 0)
            enr.loc[mask, "export_profit_share"] = float(row.get("export_profit_share", 0) or 0)
            print(f"{y}年 {stkcd} 已保存字段: export_intensity, export_profit_share, foreign/domestic_revenue, foreign/domestic_profit")
            changed = True
        if changed:
            ENRICH_PATH.parent.mkdir(parents=True, exist_ok=True)
            enr.to_csv(ENRICH_PATH, index=False)
            print(f"企业 {stkcd} 写入已落盘：{ENRICH_PATH}")
    # 插补：对 2000-2024 所有行用层级插补策略补齐缺失（不会覆盖已有值，提供 *_imputed 标记位）
    enr = impute_columns(enr)
    ENRICH_PATH.parent.mkdir(parents=True, exist_ok=True)
    enr.to_csv(ENRICH_PATH, index=False)
    return ENRICH_PATH
