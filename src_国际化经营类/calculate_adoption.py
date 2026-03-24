from pathlib import Path
from typing import Optional
from src.utils.paths import dataset_dir, mappings_dir


def load_standards():
    import pandas as pd
    p = dataset_dir() / "standards_adoption_raw.csv"
    if not p.exists() or p.stat().st_size == 0:
        return pd.DataFrame(columns=["std_code", "title", "ccs_code", "adoption_type", "pub_year", "adoption_weight"])
    try:
        return pd.read_csv(p)
    except Exception:
        return pd.DataFrame(columns=["std_code", "title", "ccs_code", "adoption_type", "pub_year", "adoption_weight"])


def load_ccs_mapping():
    import pandas as pd
    p = mappings_dir() / "ccs_to_gb4754.csv"
    if not p.exists():
        return pd.DataFrame(columns=["ccs_code", "industry4"])
    return pd.read_csv(p)


def compute_adoption_ratio():
    import pandas as pd
    df = load_standards()
    if df.empty:
        out = dataset_dir() / "adoption_by_industry_year.csv"
        pd.DataFrame(columns=["industry4", "year", "total_count", "weighted_sum", "adoption_ratio"]).to_csv(out, index=False)
        return out
    map_df = load_ccs_mapping()
    df["ccs_code"] = df["ccs_code"].fillna("")
    if not map_df.empty:
        m = df.merge(map_df, on="ccs_code", how="left")
    else:
        m = df.copy()
        m["industry4"] = ""
    m["pub_year"] = m["pub_year"].fillna(0).astype(int)
    m["adoption_weight"] = m["adoption_weight"].fillna(0.0).astype(float)
    g = m.groupby(["industry4", "pub_year"])
    rows = []
    for (ind, y), sub in g:
        total = len(sub)
        wsum = float(sub["adoption_weight"].sum())
        ratio = (wsum / total) if total else 0.0
        rows.append({"industry4": ind, "year": int(y), "total_count": int(total), "weighted_sum": wsum, "adoption_ratio": ratio})
    res = pd.DataFrame(rows)
    out = dataset_dir() / "adoption_by_industry_year.csv"
    res.to_csv(out, index=False)
    return out


def compute_x_leader():
    import pandas as pd
    stds = load_standards()
    map_df = load_ccs_mapping()
    rel_path = dataset_dir() / "iso_iec_related_standards.csv"
    if not rel_path.exists() or stds.empty or rel_path.stat().st_size == 0:
        out = dataset_dir() / "x_leader_by_industry_year.csv"
        pd.DataFrame(columns=["industry4", "year", "x_leader"]).to_csv(out, index=False)
        return out
    try:
        rel = pd.read_csv(rel_path)
    except Exception:
        out = dataset_dir() / "x_leader_by_industry_year.csv"
        pd.DataFrame(columns=["industry4", "year", "x_leader"]).to_csv(out, index=False)
        return out
    m = stds.merge(rel[["std_code"]].drop_duplicates(), on="std_code", how="inner")
    if not map_df.empty:
        m = m.merge(map_df, on="ccs_code", how="left")
    else:
        m["industry4"] = ""
    m["pub_year"] = m["pub_year"].fillna(0).astype(int)
    g = m.groupby(["industry4", "pub_year"])
    rows = []
    for (ind, y), sub in g:
        cnt = len(sub)
        rows.append({"industry4": ind, "year": int(y), "x_leader": int(cnt)})
    res = pd.DataFrame(rows)
    out = dataset_dir() / "x_leader_by_industry_year.csv"
    res.to_csv(out, index=False)
    return out


def run_all():
    compute_adoption_ratio()
    compute_x_leader()


if __name__ == "__main__":
    run_all()
