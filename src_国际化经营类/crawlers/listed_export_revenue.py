from pathlib import Path
from typing import Optional
from src.utils.paths import dataset_dir
from src.sources.akshare_exports import fetch_export_by_firm_year
from src.sources.tushare_exports import fetch_export_by_firm_year_tushare


def financial_notes_dir() -> Path:
    d = dataset_dir() / "financial_notes"
    d.mkdir(parents=True, exist_ok=True)
    return d


def parse_excel(fp: Path, stkcd: str, year: int):
    import pandas as pd
    xl = pd.ExcelFile(fp)
    res = []
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        cols = [str(c) for c in df.columns]
        foreign_cols = [c for c in cols if "国外" in c or "境外" in c or "海外" in c]
        domestic_cols = [c for c in cols if "国内" in c or "境内" in c]
        revenue_cols = [c for c in cols if "收入" in c]
        profit_cols = [c for c in cols if "利润" in c]
        ycols = [c for c in cols if "年" in c]
        if len(revenue_cols) == 0:
            continue
        df2 = df.copy()
        df2.columns = cols
        df2["stkcd"] = stkcd
        df2["year"] = year
        df2["foreign_revenue"] = 0.0
        df2["domestic_revenue"] = 0.0
        df2["foreign_profit"] = 0.0
        df2["domestic_profit"] = 0.0
        if foreign_cols:
            for c in foreign_cols:
                if c in df2.columns:
                    df2["foreign_revenue"] = df2["foreign_revenue"] + pd.to_numeric(df2[c], errors="coerce").fillna(0)
        if domestic_cols:
            for c in domestic_cols:
                if c in df2.columns:
                    df2["domestic_revenue"] = df2["domestic_revenue"] + pd.to_numeric(df2[c], errors="coerce").fillna(0)
        if profit_cols:
            for c in profit_cols:
                if "国外" in c or "境外" in c or "海外" in c:
                    df2["foreign_profit"] = df2["foreign_profit"] + pd.to_numeric(df2[c], errors="coerce").fillna(0)
                if "国内" in c or "境内" in c:
                    df2["domestic_profit"] = df2["domestic_profit"] + pd.to_numeric(df2[c], errors="coerce").fillna(0)
        s = df2[["stkcd", "year", "foreign_revenue", "domestic_revenue", "foreign_profit", "domestic_profit"]].sum(numeric_only=False)
        res.append(s.to_dict())
    if len(res) == 0:
        return None
    import pandas as pd
    d = pd.DataFrame(res).groupby(["stkcd", "year"]).sum().reset_index()
    return d


def extract_and_save_exports(control_df):
    import pandas as pd
    notes_dir = financial_notes_dir()
    rows = []
    seen = set()
    cache = {}
    for _, row in control_df.iterrows():
        stkcd = str(row.get("stkcd", "")).strip().zfill(6)
        year = int(float(row.get("year", 0)))
        key = (stkcd, year)
        if key in seen:
            continue
        seen.add(key)
        found = False
        # 优先使用本地财报附注
        for pattern in [f"{stkcd}_{year}", f"{stkcd}-{year}", f"{stkcd}{year}", f"{year}_{stkcd}"]:
            for fp in notes_dir.glob(f"*{pattern}*.xlsx"):
                d = parse_excel(fp, stkcd, year)
                if d is not None and not d.empty:
                    rows.append(d.iloc[0].to_dict())
                    found = True
                    break
            if found:
                break
        # 若未找到，优先尝试 Tushare 地区构成接口（如设置了 TUSHARE_TOKEN）
        if not found:
            try:
                if stkcd in cache and cache[stkcd].get("source") == "tushare":
                    dft = cache[stkcd]["df"]
                else:
                    dft = fetch_export_by_firm_year_tushare(stkcd)
                    if dft is not None and not dft.empty:
                        cache[stkcd] = {"source": "tushare", "df": dft}
                if dft is not None and not dft.empty:
                    dft_y = dft[dft["year"] == year]
                    if not dft_y.empty:
                        rows.append(dft_y.iloc[0].to_dict())
                        found = True
            except Exception:
                pass
        # 若仍未找到，则尝试 Akshare 营收按地区接口
        if not found:
            try:
                if stkcd in cache and cache[stkcd].get("source") == "akshare":
                    dfa = cache[stkcd]["df"]
                else:
                    dfa = fetch_export_by_firm_year(stkcd)
                    if dfa is not None and not dfa.empty:
                        cache[stkcd] = {"source": "akshare", "df": dfa}
                if dfa is not None and not dfa.empty:
                    dfa_y = dfa[dfa["year"] == year]
                    if not dfa_y.empty:
                        rows.append(dfa_y.iloc[0].to_dict())
                        found = True
            except Exception:
                pass
    if len(rows) == 0:
        out = dataset_dir() / "listed_export_by_firm_year.csv"
        pd.DataFrame(columns=["stkcd", "year", "foreign_revenue", "domestic_revenue", "foreign_profit", "domestic_profit", "export_intensity", "export_profit_share"]).to_csv(out, index=False)
        return out
    df = pd.DataFrame(rows)
    df["total_revenue"] = df["foreign_revenue"].fillna(0) + df["domestic_revenue"].fillna(0)
    df["total_profit"] = df["foreign_profit"].fillna(0) + df["domestic_profit"].fillna(0)
    df["export_intensity"] = df.apply(lambda r: (r["foreign_revenue"] / r["total_revenue"]) if r["total_revenue"] else 0.0, axis=1)
    df["export_profit_share"] = df.apply(lambda r: (r["foreign_profit"] / r["total_profit"]) if r["total_profit"] else 0.0, axis=1)
    out = dataset_dir() / "listed_export_by_firm_year.csv"
    df[["stkcd", "year", "foreign_revenue", "domestic_revenue", "foreign_profit", "domestic_profit", "export_intensity", "export_profit_share"]].to_csv(out, index=False)
    try:
        for _, r in df.iterrows():
            print(f"{int(r['year'])}年 {str(r['stkcd']).zfill(6)} 出口数据已保存: export_intensity={r['export_intensity']:.6f}, export_profit_share={r['export_profit_share']:.6f}")
    except Exception:
        pass
    return out
