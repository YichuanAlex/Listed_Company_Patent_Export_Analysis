import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.calculate_adoption import run_all
from src.merge_panel import merge_all
from src.regression_analysis import run_baseline, run_iv
from src.utils.paths import ensure_dirs


def main():
    ensure_dirs()
    run_all()
    merge_all()
    run_baseline()
    run_iv()
    return 0


if __name__ == "__main__":
    sys.exit(main())
