from pathlib import Path
from typing import Optional
from src.utils.paths import dataset_dir


def read_alias_mapping() -> Optional[Path]:
    p = dataset_dir() / "listed_to_patentee_aliases.csv"
    if p.exists():
        return p
    return None


def load_alias_df():
    import pandas as pd
    p = read_alias_mapping()
    if p is None:
        return pd.DataFrame(columns=["stkcd", "patentee"])
    return pd.read_csv(p)


def scan_cnipa_exports_dir() -> Path:
    d = dataset_dir() / "cnipa_exports"
    d.mkdir(parents=True, exist_ok=True)
    return d


def read_cnipa_file(fp: Path):
    import pandas as pd
    if fp.suffix.lower() in [".xlsx", ".xls"]:
        return pd.read_excel(fp)
    if fp.suffix.lower() == ".csv":
        return pd.read_csv(fp)
    return None


def normalize_name(x: str) -> str:
    return str(x).strip().replace("（", "(").replace("）", ")")


def aggregate_and_save_patents():
    import pandas as pd
    alias_df = load_alias_df()
    exp_dir = scan_cnipa_exports_dir()
    # 读取已有聚合，便于跳过
    existing = None
    out = dataset_dir() / "patents_by_firm_year.csv"
    if out.exists():
        try:
            existing = pd.read_csv(out)
            existing["stkcd"] = existing["stkcd"].astype(str).str.zfill(6)
            existing["year"] = existing["year"].astype(int)
        except Exception:
            existing = None
    rows = []
    for fp in exp_dir.glob("*"):
        df = read_cnipa_file(fp)
        if df is None:
            continue
        cols = [c for c in df.columns]
        patentee_col = None
        year_col = None
        type_col = None
        cite_col = None
        for c in cols:
            if "权人" in c or "申请人" in c:
                patentee_col = c
            if "年" in c and ("公开" in c or "申请" in c or "授权" in c):
                year_col = c
            if "类型" in c:
                type_col = c
            if "被引" in c or "引用" in c:
                cite_col = c
        if patentee_col is None or year_col is None:
            continue
        df["patentee_norm"] = df[patentee_col].astype(str).map(normalize_name)
        df["y"] = pd.to_numeric(df[year_col], errors="coerce")
        if type_col and type_col in df.columns:
            df["type_norm"] = df[type_col].astype(str)
        else:
            df["type_norm"] = ""
        if cite_col and cite_col in df.columns:
            df["cite"] = pd.to_numeric(df[cite_col], errors="coerce").fillna(0)
        else:
            df["cite"] = 0
        g = df.groupby(["patentee_norm", "y"], dropna=True)
        for (pname, y), sub in g:
            if y is None or pd.isna(y):
                continue
            total = len(sub)
            inv = len(sub[sub["type_norm"].str.contains("发明")])
            util = len(sub[sub["type_norm"].str.contains("实用新型")])
            cite = float(sub["cite"].sum())
            rows.append({"patentee": pname, "year": int(y), "applications": int(total), "invention": int(inv), "utility": int(util), "citations": cite})
    pat_df = pd.DataFrame(rows)
    if pat_df.empty:
        pd.DataFrame(columns=["stkcd", "year", "applications", "invention", "utility", "citations", "patent_stock", "invention_ratio"]).to_csv(out, index=False)
        return out
    alias_df["patentee_norm"] = alias_df["patentee"].astype(str).map(normalize_name)
    m = pat_df.merge(alias_df[["stkcd", "patentee_norm"]], left_on="patentee", right_on="patentee_norm", how="left")
    m = m.drop(columns=["patentee_norm"])
    m["stkcd"] = m["stkcd"].fillna("")
    if "stkcd" not in m.columns:
        m["stkcd"] = ""
    m["applications"] = m["applications"].fillna(0).astype(int)
    m["invention"] = m["invention"].fillna(0).astype(int)
    m["utility"] = m["utility"].fillna(0).astype(int)
    m["citations"] = m["citations"].fillna(0).astype(float)
    m = m.sort_values(["stkcd", "year"])
    stocks = []
    for k, sub in m.groupby("stkcd"):
        csum = 0
        for _, row in sub.iterrows():
            csum += int(row["applications"])
            stocks.append(csum)
    m["patent_stock"] = stocks
    m["invention_ratio"] = m.apply(lambda r: (r["invention"] / r["applications"]) if r["applications"] else 0.0, axis=1)
    res = m[["stkcd", "year", "applications", "invention", "utility", "citations", "patent_stock", "invention_ratio"]]
    # 跳过已存在的记录
    if existing is not None and not existing.empty:
        before = len(res)
        res = res.merge(existing[["stkcd", "year"]], on=["stkcd", "year"], how="left", indicator=True)
        res = res[res["_merge"] == "left_only"].drop(columns=["_merge"])
        skipped = before - len(res)
        if skipped:
            print(f"专利聚合：跳过已存在记录 {skipped} 条")
    res.to_csv(out, index=False)
    for _, r in res.iterrows():
        print(f"{int(r['year'])}年 {str(r['stkcd']).zfill(6)} 专利数据已保存: applications={int(r['applications'])}, invention={int(r['invention'])}, utility={int(r['utility'])}, citations={int(r['citations'])}")
    return out
