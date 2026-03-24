from typing import Optional
import os
import re
import pandas as pd


def _code_to_ts(stkcd: str) -> str:
    s = str(stkcd).zfill(6)
    if s.startswith(("60", "68", "900")):
        return f"{s}.SH"
    return f"{s}.SZ"


def _region_domestic(name: str) -> bool:
    n = str(name)
    domestic_kw = ["中国", "内地", "境内", "国内", "大陆", "本土"]
    prov_kw = ["省", "市", "自治区", "北京", "上海", "天津", "重庆", "新疆", "西藏", "宁夏", "内蒙古", "香港", "澳门", "台湾"]
    if any(k in n for k in domestic_kw):
        return True
    if any(k in n for k in prov_kw):
        return True
    foreign_kw = ["海外", "境外", "国外", "国际", "出口"]
    if any(k in n for k in foreign_kw):
        return False
    return True


def fetch_export_by_firm_year_tushare(stkcd: str) -> Optional[pd.DataFrame]:
    token = os.getenv("TUSHARE_TOKEN", "")
    if not token:
        return None
    try:
        import tushare as ts
    except Exception:
        return None
    try:
        pro = ts.pro_api(token)
        ts_code = _code_to_ts(stkcd)
        df = pro.fina_mainbz(ts_code=ts_code, type="D")  # D: 地区构成
        if df is None or df.empty:
            return None
        # 字段：bz_item(地区), bz_sales(金额), end_date(YYYYMMDD)
        df["year"] = df["end_date"].astype(str).str[:4].astype(int)
        df["is_domestic"] = df["bz_item"].astype(str).map(_region_domestic)
        df["revenue"] = pd.to_numeric(df.get("bz_sales", 0), errors="coerce").fillna(0.0)
        g = df.groupby(["year", "is_domestic"]).agg(revenue=("revenue", "sum")).reset_index()
        if g.empty:
            return None
        pivot = g.pivot(index="year", columns="is_domestic", values="revenue").fillna(0.0).reset_index()
        pivot.columns = ["year", "domestic_revenue", "foreign_revenue"] if True in pivot.columns else ["year", "foreign_revenue"]
        # 标准列
        if "foreign_revenue" not in pivot.columns:
            pivot["foreign_revenue"] = 0.0
        if "domestic_revenue" not in pivot.columns:
            pivot["domestic_revenue"] = 0.0
        pivot["stkcd"] = str(stkcd).zfill(6)
        pivot["foreign_profit"] = 0.0
        pivot["domestic_profit"] = 0.0
        pivot["total_revenue"] = pivot["foreign_revenue"] + pivot["domestic_revenue"]
        pivot["export_intensity"] = pivot.apply(lambda r: (r["foreign_revenue"] / r["total_revenue"]) if r["total_revenue"] else 0.0, axis=1)
        pivot["export_profit_share"] = 0.0
        cols = ["stkcd", "year", "foreign_revenue", "domestic_revenue", "foreign_profit", "domestic_profit", "export_intensity", "export_profit_share"]
        return pivot[cols].sort_values(["stkcd", "year"])
    except Exception:
        return None
