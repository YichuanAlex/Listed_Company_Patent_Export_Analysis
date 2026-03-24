from pathlib import Path
from src.utils.paths import dataset_dir


def run_baseline():
    import pandas as pd
    from linearmodels.panel import PanelOLS
    dfp = dataset_dir() / "panel_merged.csv"
    if not dfp.exists():
        return None
    df = pd.read_csv(dfp)
    if "export_intensity" not in df.columns and "ExportIntensity" in df.columns:
        df = df.rename(columns={"ExportIntensity": "export_intensity"})
    if "adoption_ratio" not in df.columns:
        return None
    df["firm"] = df["stkcd"]
    df["time"] = df["year"].astype(int)
    controls = []
    for c in ["Size", "FirmAge2", "Lev", "ROA"]:
        if c in df.columns:
            controls.append(c)
    cols = ["export_intensity", "adoption_ratio"] + controls + ["firm", "time"]
    d = df[[c for c in cols if c in df.columns]].dropna()
    if d.empty:
        return None
    d = d.set_index(["firm", "time"])
    y = d["export_intensity"]
    X = d.drop(columns=["export_intensity"])
    mod = PanelOLS(y, X, entity_effects=True, time_effects=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    outp = dataset_dir() / "regression_results.txt"
    outp.write_text(str(res.summary))
    coef_df = res.params.rename("coef").to_frame()
    coef_df["std_err"] = res.std_errors
    coef_df["p_value"] = res.pvalues
    coef_df.reset_index().rename(columns={"index": "term"}).to_csv(dataset_dir() / "regression_coefficients.csv", index=False)
    return outp


def run_iv():
    import pandas as pd
    import statsmodels.formula.api as smf
    dfp = dataset_dir() / "panel_merged.csv"
    if not dfp.exists():
        return None
    df = pd.read_csv(dfp)
    if "export_intensity" not in df.columns:
        return None
    if "adoption_ratio" not in df.columns:
        return None
    if "adoption_ratio_lag" not in df.columns:
        df = df.sort_values(["stkcd", "year"])
        df["adoption_ratio_lag"] = df.groupby("Ind")["adoption_ratio"].shift(1)
    df = df.dropna(subset=["export_intensity", "adoption_ratio", "adoption_ratio_lag"])
    if df.empty:
        return None
    f = "export_intensity ~ 1 + adoption_ratio + Size + Lev + ROA"
    outp = dataset_dir() / "iv_placeholder.txt"
    outp.write_text(f)
    return outp


def run_baseline_profit():
    import pandas as pd
    from linearmodels.panel import PanelOLS
    dfp = dataset_dir() / "panel_merged.csv"
    if not dfp.exists():
        return None
    df = pd.read_csv(dfp)
    if "export_profit_share" not in df.columns and "ExportProfitShare" in df.columns:
        df = df.rename(columns={"ExportProfitShare": "export_profit_share"})
    if "export_profit_share" not in df.columns:
        return None
    if "adoption_ratio" not in df.columns:
        return None
    df["firm"] = df["stkcd"]
    df["time"] = df["year"].astype(int)
    controls = []
    for c in ["Size", "FirmAge2", "Lev", "ROA"]:
        if c in df.columns:
            controls.append(c)
    cols = ["export_profit_share", "adoption_ratio"] + controls + ["firm", "time"]
    d = df[[c for c in cols if c in df.columns]].dropna()
    if d.empty:
        return None
    d = d.set_index(["firm", "time"])
    y = d["export_profit_share"]
    X = d.drop(columns=["export_profit_share"])
    mod = PanelOLS(y, X, entity_effects=True, time_effects=True)
    res = mod.fit(cov_type="clustered", cluster_entity=True)
    outp = dataset_dir() / "regression_results_profit.txt"
    outp.write_text(str(res.summary))
    coef_df = res.params.rename("coef").to_frame()
    coef_df["std_err"] = res.std_errors
    coef_df["p_value"] = res.pvalues
    coef_df.reset_index().rename(columns={"index": "term"}).to_csv(dataset_dir() / "regression_coefficients_profit.csv", index=False)
    return outp


def main():
    run_baseline()
    run_iv()
    run_baseline_profit()


if __name__ == "__main__":
    main()
