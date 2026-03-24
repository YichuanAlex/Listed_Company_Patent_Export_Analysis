import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.pipeline.enrich_control import enrich_control_table


def main():
    p = enrich_control_table()
    print(f"已输出扩展表: {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
