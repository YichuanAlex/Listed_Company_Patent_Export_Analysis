from pathlib import Path
from src.utils.paths import dataset_dir, control_variables_paths


def load_control_df():
    import pandas as pd
    enriched = dataset_dir() / "control_enriched.csv"
    if enriched.exists():
        try:
            df = pd.read_csv(enriched, low_memory=False)
            return df
        except Exception:
            pass
    p = control_variables_paths()["csv"]
    if p.exists():
        return pd.read_csv(p)
    p2 = control_variables_paths()["xlsx"]
    if p2.exists():
        return pd.read_excel(p2)
    raise FileNotFoundError("control variables not found")


def merge_all():
    import pandas as pd
    control = load_control_df()
    control["year"] = control["year"].apply(lambda x: int(float(x)))
    if "Ind" in control.columns:
        control["Ind"] = control["Ind"].astype(str)
    if "Industry" in control.columns:
        control["Industry"] = control["Industry"].astype(str)
    if "stkcd" in control.columns:
        control["stkcd"] = control["stkcd"].astype(str).str.zfill(6)
    exports = dataset_dir() / "listed_export_by_firm_year.csv"
    patents = dataset_dir() / "patents_by_firm_year.csv"
    adoption = dataset_dir() / "adoption_by_industry_year.csv"
    xlead = dataset_dir() / "x_leader_by_industry_year.csv"
    df = control.copy()
    if exports.exists():
        e = pd.read_csv(exports)
        if "stkcd" in e.columns:
            e["stkcd"] = e["stkcd"].astype(str).str.zfill(6)
        if "year" in e.columns:
            e["year"] = e["year"].astype(int)
        df = df.merge(e, on=["stkcd", "year"], how="left")
    if patents.exists():
        p = pd.read_csv(patents)
        p["year"] = p["year"].astype(int)
        df = df.merge(p, on=["stkcd", "year"], how="left")
    if adoption.exists():
        a = pd.read_csv(adoption)
        a["year"] = a["year"].astype(int)
        if "industry4" in a.columns:
            a["industry4"] = a["industry4"].astype(str)
        if "Ind" in df.columns:
            a = a.rename(columns={"industry4": "Ind"})
            a["Ind"] = a["Ind"].astype(str)
            df = df.merge(a, on=["Ind", "year"], how="left")
        else:
            df = df.merge(a, left_on=["Industry", "year"], right_on=["industry4", "year"], how="left")
    if xlead.exists():
        xl = pd.read_csv(xlead)
        xl["year"] = xl["year"].astype(int)
        if "industry4" in xl.columns:
            xl["industry4"] = xl["industry4"].astype(str)
        if "Ind" in df.columns:
            xl = xl.rename(columns={"industry4": "Ind"})
            xl["Ind"] = xl["Ind"].astype(str)
            df = df.merge(xl, on=["Ind", "year"], how="left")
        else:
            df = df.merge(xl, left_on=["Industry", "year"], right_on=["industry4", "year"], how="left")
    out = dataset_dir() / "panel_merged.csv"
    df.to_csv(out, index=False)
    return out


if __name__ == "__main__":
    merge_all()
