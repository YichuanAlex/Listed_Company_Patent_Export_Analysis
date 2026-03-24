from pathlib import Path
import time
import re
from typing import List, Dict
from src.utils.paths import dataset_dir


def fetch_html(url: str, delay: float = 0.6) -> str:
    import requests
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers, timeout=25)
    time.sleep(delay)
    r.raise_for_status()
    r.encoding = r.apparent_encoding
    return r.text


def extract_detail_links(html: str) -> List[str]:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    links = []
    for a in soup.find_all("a", href=True):
        t = a.get_text(strip=True)
        if "相关国家标准" in t or "详细" in t or "详情" in t:
            href = a["href"]
            if href.startswith("http"):
                links.append(href)
            else:
                if href.startswith("/"):
                    links.append("https://std.samr.gov.cn" + href)
    return list(dict.fromkeys(links))


def extract_std_codes(html: str) -> List[str]:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    raw = soup.get_text(" ", strip=True)
    codes = re.findall(r"(GB/T?\s*\d{1,6}(?:\.\d+)?[-–—]\d{4})", raw)
    return list(dict.fromkeys([c.replace("\xa0", " ").strip() for c in codes]))


def crawl_related():
    list_urls = [
        "https://std.samr.gov.cn/gj/orgCn?type=ISO",
        "https://std.samr.gov.cn/gj/orgCn?type=IEC",
    ]
    codes = []
    for u in list_urls:
        try:
            h = fetch_html(u)
        except:
            continue
        detail_links = extract_detail_links(h)
        for d in detail_links[:50]:
            try:
                dh = fetch_html(d)
            except:
                continue
            sc = extract_std_codes(dh)
            for c in sc:
                codes.append({"std_code": c, "source_url": d})
    return codes


def crawl_and_save():
    import pandas as pd
    rows = crawl_related()
    df = pd.DataFrame(rows)
    out = dataset_dir() / "iso_iec_related_standards.csv"
    df.to_csv(out, index=False)
    try:
        print(f"ISO/IEC 相关国家标准采集：{len(df)} 条，已保存到 {out}")
    except Exception:
        pass
    return out


if __name__ == "__main__":
    crawl_and_save()
