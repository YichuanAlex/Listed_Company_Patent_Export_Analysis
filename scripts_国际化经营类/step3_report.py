import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.report.reporting import generate_all
from src.utils.paths import ensure_dirs


def main():
    ensure_dirs()
    generate_all()
    return 0


if __name__ == "__main__":
    sys.exit(main())
