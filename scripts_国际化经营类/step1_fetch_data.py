import argparse
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.utils.paths import ensure_dirs, dataset_dir, control_variables_paths
from src.utils.io import load_control_df_strict
from src.pipeline.enrich_control import enrich_control_table


def load_control_dataframe():
    return load_control_df_strict()


def run_iso_iec_org():
    from src.crawlers.iso_iec_org import fetch_and_save_org_tables
    fetch_and_save_org_tables()
    try:
        from src.crawlers.iso_iec_related import crawl_and_save
        crawl_and_save()
    except Exception:
        pass


def run_standards_crawler():
    try:
        from src.crawlers.standards_samr import crawl_and_save_standards
        crawl_and_save_standards(seeds=None, years=None, max_pages=1000, delay=0.6)
    except Exception:
        pass


def run_patent_aggregator():
    from src.crawlers.cnipa_patent import aggregate_and_save_patents
    aggregate_and_save_patents()


def run_listed_export_extractor(df):
    from src.crawlers.listed_export_revenue import extract_and_save_exports
    extract_and_save_exports(df)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", type=str, default="2000-2024")
    parser.add_argument("--delay", type=float, default=1.0)
    args = parser.parse_args()
    ensure_dirs()
    df = load_control_dataframe()
    y = None
    if args.years:
        if "-" in args.years:
            a, b = args.years.split("-")
            y = (int(a), int(b))
        else:
            v = int(args.years)
            y = (v, v)
    run_iso_iec_org()
    run_standards_crawler()
    run_patent_aggregator()
    run_listed_export_extractor(df)
    enrich_control_table()
    out = dataset_dir() / "step1_done.flag"
    out.write_text("ok")


if __name__ == "__main__":
    sys.exit(main())
