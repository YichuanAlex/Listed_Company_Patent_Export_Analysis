from pathlib import Path
import time
import re
from typing import List, Tuple
from src.utils.paths import dataset_dir


def fetch_html(url: str, delay: float = 0.5) -> str:
    import requests
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers, timeout=20)
    time.sleep(delay)
    r.raise_for_status()
    r.encoding = r.apparent_encoding
    return r.text


def parse_table(html: str) -> List[Tuple[str, str, str, str]]:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    rows = []
    tables = soup.find_all("table")
    for t in tables:
        body = t.find("tbody") or t
        for tr in body.find_all("tr"):
            cols = [c.get_text(strip=True) for c in tr.find_all(["td", "th"])]
            if len(cols) >= 4:
                code = cols[0]
                zh = cols[1]
                en = cols[2]
                org = cols[3]
                m = re.search(r"TC|SC", str(code))
                if m:
                    rows.append((code, zh, en, org))
    return rows


def fetch_org(type_name: str) -> List[Tuple[str, str, str, str]]:
    url = f"https://std.samr.gov.cn/gj/orgCn?type={type_name}"
    html = fetch_html(url)
    return parse_table(html)


def save_rows(rows: List[Tuple[str, str, str, str]], type_name: str) -> Path:
    import pandas as pd
    df = pd.DataFrame(rows, columns=["committee", "chinese_name", "english_name", "domestic_org"])
    out = dataset_dir() / f"{type_name.lower()}_org_mapping.csv"
    df.to_csv(out, index=False)
    try:
        print(f"{type_name} 对口机构抓取完成：{len(df)} 条，已保存到 {out}")
    except Exception:
        pass
    return out


def fetch_and_save_org_tables() -> None:
    all_rows = []
    for t in ["ISO", "IEC"]:
        rows = fetch_org(t)
        if rows:
            save_rows(rows, t)
            for r in rows:
                all_rows.append((t,) + r)
    if all_rows:
        import pandas as pd
        df = pd.DataFrame(all_rows, columns=["type", "committee", "chinese_name", "english_name", "domestic_org"])
        out = dataset_dir() / "iso_iec_org_mapping.csv"
        df.to_csv(out, index=False)
        try:
            print(f"ISO/IEC 对口机构合并保存：{len(df)} 条 -> {out}")
        except Exception:
            pass
