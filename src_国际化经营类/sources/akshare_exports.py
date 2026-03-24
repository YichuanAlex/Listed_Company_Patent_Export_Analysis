from typing import Optional, Dict, List
import re
import pandas as pd


def _code_to_symbol_variants(stkcd: str) -> List[str]:
    s = str(stkcd).zfill(6)
    cands = []
    # 东方财富/akshare 通常使用 sh/sz 前缀的小写
    if s.startswith(("60", "68", "900")):
        cands += [f"sh{s}", f"SH{s}", s]
    else:
        cands += [f"sz{s}", f"SZ{s}", s]
    return cands


def _try_functions(symbols: List[str]) -> Optional[pd.DataFrame]:
    try:
        import akshare as ak
    except Exception:
        return None
    attempts = []
    for sym in symbols:
        # 主营构成-按地区
        attempts.append(("stock_zygc_em", dict(symbol=sym, indicator="按地区")))
        # 不带 indicator 的兼容
        attempts.append(("stock_zygc_em", dict(symbol=sym)))
        # 备用接口（若存在）
        attempts.append(("stock_zygc_ym", dict(symbol=sym)))
    for fn, kw in attempts:
        try:
            func = getattr(ak, fn, None)
            if func is None:
                continue
            df = func(**kw)
            if isinstance(df, pd.DataFrame) and not df.empty:
                return df
        except Exception:
            continue
    return None


def _region_domestic(name: str) -> bool:
    n = str(name)
    domestic_kw = ["中国", "内地", "境内", "国内", "大陆", "本土"]
    # 省市自治区直辖市常见字眼
    prov_kw = ["省", "市", "自治区", "北京", "上海", "天津", "重庆", "新疆", "西藏", "宁夏", "内蒙古", "香港", "澳门", "台湾"]
    if any(k in n for k in domestic_kw):
        return True
    if any(k in n for k in prov_kw):
        return True
    # 明确国外
    foreign_kw = ["海外", "境外", "国外", "国际", "出口"]
    if any(k in n for k in foreign_kw):
        return False
    return True


def _infer_year(x: str) -> Optional[int]:
    if not isinstance(x, str):
        x = str(x)
    m = re.search(r"(20\d{2}|19\d{2})", x)
    if m:
        try:
            return int(m.group(1))
        except Exception:
            return None
    return None


def fetch_export_by_firm_year(stkcd: str) -> Optional[pd.DataFrame]:
    symbols = _code_to_symbol_variants(stkcd)
    df = _try_functions(symbols)
    if df is None or df.empty:
        return None
    cols = [str(c) for c in df.columns]
    # 尝试识别列名
    col_region = None
    for c in cols:
        if "地区" in c or "区域" in c or "构成项目" in c:
            col_region = c
            break
    # akshare 常见结构：'分类类型' 为 '按地区分类'，地区值位于 '主营构成'
    col_class = None
    if col_region is None:
        for c in cols:
            if "分类类型" in c:
                col_class = c
                break
        for c in cols:
            if "主营构成" in c:
                col_region = c
                break
    col_revenue = None
    for c in cols:
        if "收入" in c or "营业" in c or "金额" in c or "营业收入" in c:
            col_revenue = c
            break
    col_profit = None
    for c in cols:
        if "利润" in c:
            col_profit = c
            break
    col_period = None
    for c in cols:
        if "日期" in c or "报告期" in c or "时间" in c or "期" in c or "报告名称" in c:
            col_period = c
            break
    if col_region is None or col_revenue is None:
        return None
    work = df.copy()
    work.columns = cols
    # 仅保留按地区分类的记录（若存在分类列）
    if col_class and col_class in work.columns:
        try:
            work = work[work[col_class].astype(str).str.contains("地区")]
        except Exception:
            pass
    if col_period is None and "报告期" in work.columns:
        col_period = "报告期"
    if col_period is None:
        work["year"] = work.apply(lambda r: _infer_year("".join([str(v) for v in r.values])), axis=1)
    else:
        work["year"] = work[col_period].astype(str).map(_infer_year)
    work["is_domestic"] = work[col_region].astype(str).map(_region_domestic)
    work["revenue"] = pd.to_numeric(work[col_revenue], errors="coerce").fillna(0.0)
    if col_profit and col_profit in work.columns:
        work["profit"] = pd.to_numeric(work[col_profit], errors="coerce").fillna(0.0)
    else:
        work["profit"] = 0.0
    g = work.groupby(["year", "is_domestic"], dropna=True).agg(revenue=("revenue", "sum"), profit=("profit", "sum")).reset_index()
    if g.empty:
        return None
    pivot = g.pivot(index="year", columns="is_domestic", values=["revenue", "profit"]).fillna(0.0)
    pivot.columns = [f"{a}_{'domestic' if b else 'foreign'}" for a, b in pivot.columns]
    pivot = pivot.reset_index()
    pivot["stkcd"] = str(stkcd).zfill(6)
    pivot["foreign_revenue"] = pivot.get("revenue_foreign", 0.0)
    pivot["domestic_revenue"] = pivot.get("revenue_domestic", 0.0)
    pivot["foreign_profit"] = pivot.get("profit_foreign", 0.0)
    pivot["domestic_profit"] = pivot.get("profit_domestic", 0.0)
    pivot["total_revenue"] = pivot["foreign_revenue"] + pivot["domestic_revenue"]
    pivot["total_profit"] = pivot["foreign_profit"] + pivot["domestic_profit"]
    pivot["export_intensity"] = pivot.apply(lambda r: (r["foreign_revenue"] / r["total_revenue"]) if r["total_revenue"] else 0.0, axis=1)
    pivot["export_profit_share"] = pivot.apply(lambda r: (r["foreign_profit"] / r["total_profit"]) if r["total_profit"] else 0.0, axis=1)
    return pivot[["stkcd", "year", "foreign_revenue", "domestic_revenue", "foreign_profit", "domestic_profit", "export_intensity", "export_profit_share"]].sort_values(["stkcd", "year"])
