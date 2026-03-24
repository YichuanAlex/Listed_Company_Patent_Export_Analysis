import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.utils.paths import dataset_dir


REQUIRED_FILES = [
    "listed_export_by_firm_year.csv",
    "standards_adoption_raw.csv",
    "adoption_by_industry_year.csv",
    "x_leader_by_industry_year.csv",
    "patents_by_firm_year.csv",
    "control_enriched.csv",
    "panel_merged.csv",
]


def check_nonempty_csv(path: Path) -> bool:
    if not path.exists():
        return False
    try:
        df = pd.read_csv(path, low_memory=False)
        return df is not None and df.shape[0] > 0 and df.shape[1] > 0
    except Exception:
        return False


def main():
    ds = dataset_dir()
    ok = True
    messages = []
    for fname in REQUIRED_FILES:
        fp = ds / fname
        good = check_nonempty_csv(fp)
        status = "OK" if good else "EMPTY/MISSING"
        messages.append(f"{fname}: {status}")
        ok = ok and good
    # 关键字段检查
    checks = {
        "listed_export_by_firm_year.csv": ["stkcd", "year", "export_intensity"],
        "control_enriched.csv": ["stkcd", "year", "export_intensity", "export_profit_share"],
        "adoption_by_industry_year.csv": ["industry4", "year", "adoption_ratio"],
        "x_leader_by_industry_year.csv": ["industry4", "year", "x_leader"],
        "patents_by_firm_year.csv": ["stkcd", "year", "applications"],
        "panel_merged.csv": ["stkcd", "year"],
        "standards_adoption_raw.csv": ["std_code"],
    }
    for fname, cols in checks.items():
        fp = ds / fname
        if not fp.exists():
            continue
        try:
            df = pd.read_csv(fp, low_memory=False)
            for c in cols:
                if c not in df.columns:
                    messages.append(f"{fname}: 缺少必要列 {c}")
                    ok = False
        except Exception as e:
            messages.append(f"{fname}: 读取失败 {e}")
            ok = False
    print("\n".join(messages))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
