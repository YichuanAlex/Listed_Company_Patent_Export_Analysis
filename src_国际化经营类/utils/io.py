from typing import Optional, List
import pandas as pd
from .paths import control_variables_paths


def load_control_df_strict(use_xlsx_fallback: bool = True, cols_keep: Optional[List[str]] = None) -> pd.DataFrame:
    paths = control_variables_paths()
    dtypes = {"stkcd": "string"}
    df = None
    if paths["csv"].exists():
        df = pd.read_csv(paths["csv"], dtype=dtypes, low_memory=False)
    elif use_xlsx_fallback and paths["xlsx"].exists():
        df = pd.read_excel(paths["xlsx"], dtype=dtypes)
    else:
        raise FileNotFoundError("control variables file not found")
    if "stkcd" in df.columns:
        df["stkcd"] = df["stkcd"].astype("string").str.zfill(6)
    if "year" in df.columns:
        df["year"] = df["year"].apply(lambda x: int(float(x)))
    if cols_keep:
        exist = [c for c in cols_keep if c in df.columns]
        if exist:
            df = df[exist + [c for c in df.columns if c not in exist]]
    return df
