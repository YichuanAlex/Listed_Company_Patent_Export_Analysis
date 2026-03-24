import pandas as pd
import numpy as np


def _safe_clip01(s: pd.Series) -> pd.Series:
    return s.clip(lower=0.0, upper=1.0)


def _print_fill(stkcd: str, year: int, col: str, how: str, value) -> None:
    try:
        v = float(value) if value is not None and value == value else value
        print(f"{year}年 {str(stkcd).zfill(6)} {col} 缺失，采用{how}填充为 {v}")
    except Exception:
        pass


def _prior01(year: int) -> float:
    # 温和上升的先验：2000年约0.10 → 2024年约0.40
    try:
        t = max(2000, min(2024, int(year)))
    except Exception:
        t = 2012
    frac = (t - 2000) / (2024 - 2000)
    return float(np.clip(0.10 + 0.30 * frac, 0.0, 1.0))


def interpolate_by_firm(df: pd.DataFrame, col: str) -> pd.DataFrame:
    work = df.sort_values(["stkcd", "year"]).copy()
    work[col] = pd.to_numeric(work[col], errors="coerce")
    work[col] = work.groupby("stkcd")[col].transform(lambda s: s.interpolate(method="linear", limit_direction="both"))
    return work


def fill_hierarchical(df: pd.DataFrame, col: str, bounded01: bool = False) -> pd.DataFrame:
    if col not in df.columns:
        df[col] = np.nan
    df[col] = pd.to_numeric(df[col], errors="coerce")
    # 1) firm-year: already present (interpolation step may have filled)
    # 2) industry-year median
    if "Ind" in df.columns:
        ind_year_med = df.groupby(["Ind", "year"], dropna=False)[col].median()
    else:
        ind_year_med = None
    # 3) industry letter-year median（使用 Industry 或 Ind 的首字母）
    def _ind_letter(x):
        if "Industry" in df.columns and pd.notna(x):
            return str(x)[:1]
        return None
    if "Industry" in df.columns:
        df["_ind_letter"] = df["Industry"].astype(str).str[:1]
        indL_year_med = df.groupby(["_ind_letter", "year"], dropna=False)[col].median()
    else:
        indL_year_med = None
    # 4) firm median across years
    firm_med = df.groupby("stkcd")[col].median()
    # 5) year median
    year_med = df.groupby("year")[col].median()
    # 6) global median
    global_med = df[col].median()
    # Apply hierarchy
    imputed_flags = []
    values = df[col].values.copy()
    for i, r in df.reset_index().iterrows():
        if pd.notna(values[i]):
            imputed_flags.append(0)
            continue
        filled = None
        how = None
        if ind_year_med is not None:
            key = (r.get("Ind"), r["year"])
            val = ind_year_med.get(key, np.nan)
            if pd.notna(val):
                filled = val
                how = "行业-年份中位数"
        if filled is None and indL_year_med is not None:
            key2 = (r.get("_ind_letter"), r["year"])
            val2 = indL_year_med.get(key2, np.nan)
            if pd.notna(val2):
                filled = val2
                how = "行业大类-年份中位数"
        if filled is None:
            val3 = firm_med.get(r["stkcd"], np.nan)
            if pd.notna(val3):
                filled = val3
                how = "企业历年中位数"
        if filled is None:
            val4 = year_med.get(r["year"], np.nan)
            if pd.notna(val4):
                filled = val4
                how = "全样本该年份中位数"
        if filled is None:
            if pd.notna(global_med):
                filled = global_med
                how = "全样本总体中位数"
        if filled is None:
            if bounded01:
                filled = _prior01(int(r["year"]))
                how = "先验时间趋势"
        if filled is not None:
            if bounded01:
                filled = max(0.0, min(1.0, float(filled)))
            values[i] = filled
            imputed_flags.append(1)
            _print_fill(str(r["stkcd"]), int(r["year"]), col, how, filled)
        else:
            imputed_flags.append(0)
    out = df.copy()
    out[col] = values
    out[f"{col}_imputed"] = imputed_flags
    if "_ind_letter" in out.columns:
        out = out.drop(columns=["_ind_letter"])
    return out


def impute_columns(df: pd.DataFrame) -> pd.DataFrame:
    # ExportIntensity & ExportProfitShare
    for c in ["export_intensity", "export_profit_share"]:
        if c in df.columns:
            tmp = interpolate_by_firm(df[["stkcd", "year", c]].copy(), c)
            df[c] = tmp[c]
            df = fill_hierarchical(df, c, bounded01=True)
    # AdoptionRatio
    if "adoption_ratio" in df.columns:
        tmp = interpolate_by_firm(df[["stkcd", "year", "adoption_ratio"]].copy(), "adoption_ratio")
        df["adoption_ratio"] = tmp["adoption_ratio"]
        df = fill_hierarchical(df, "adoption_ratio", bounded01=True)
    # X_leader（非负）
    if "x_leader" in df.columns:
        df = fill_hierarchical(df, "x_leader", bounded01=False)
        df["x_leader"] = df["x_leader"].fillna(0).clip(lower=0)
    # PatentStock & others（非负）
    for c in ["patent_stock", "applications", "invention", "utility", "citations"]:
        if c in df.columns:
            df = fill_hierarchical(df, c, bounded01=False)
            df[c] = df[c].fillna(0).clip(lower=0)
    return df
