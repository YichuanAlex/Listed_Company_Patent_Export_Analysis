from pathlib import Path
import re
import time
from typing import Dict, Iterable, List, Optional, Tuple
from src.utils.paths import dataset_dir


def fetch_html(url: str, delay: float = 0.8) -> str:
    import requests
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers, timeout=30)
    time.sleep(delay)
    r.raise_for_status()
    r.encoding = r.apparent_encoding
    return r.text


def extract_adoption_type(text: str) -> Optional[str]:
    if re.search(r"等同采用", text):
        return "IDT"
    if re.search(r"等效采用", text):
        return "EQV"
    if re.search(r"修改采用", text):
        return "MOD"
    if re.search(r"非等效采用", text):
        return "NEQ"
    return None


def adoption_weight(x: Optional[str]) -> float:
    if x == "IDT":
        return 1.0
    if x == "EQV":
        return 0.8
    if x == "MOD":
        return 0.5
    if x == "NEQ":
        return 0.2
    return 0.0


def extract_ccs(text: str) -> Optional[str]:
    # 兼容“CCS”、“中标分类号”、“CCS分类号”等写法
    patterns = [
        r"CCS[:：\s]*([A-Z]\d{2}(?:\.\d+)*)",
        r"中标分类号[:：\s]*([A-Z]\d{2}(?:\.\d+)*)",
        r"分类号[:：\s]*([A-Z]\d{2}(?:\.\d+)*)",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            return m.group(1)
    return None


def extract_std_code(text: str) -> Optional[str]:
    m = re.search(r"(GB/T?\s*\d{1,6}(?:\.\d+)?[-–—]\d{4})", text)
    if m:
        return m.group(1).replace("\xa0", " ").strip()
    return None


def extract_pub_year(text: str) -> Optional[int]:
    # 优先从“发布日期：YYYY-MM-DD”抓取
    for pat in [r"发布日?期?[:：\s]*(20\d{2}|19\d{2})", r"(20\d{2}|19\d{2})[-/.年]"]:
        m = re.search(pat, text)
        if m:
            try:
                return int(m.group(1))
            except Exception:
                continue
    return None


def parse_detail_page(html: str) -> Dict[str, Optional[str]]:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    raw_text = soup.get_text(" ", strip=True)
    a_type = extract_adoption_type(raw_text)
    code = extract_std_code(raw_text)
    ccs = extract_ccs(raw_text)
    y = extract_pub_year(raw_text)
    title_el = soup.find(["h1", "h2", "title"])
    title = title_el.get_text(strip=True) if title_el else None
    return {
        "std_code": code,
        "title": title,
        "ccs_code": ccs,
        "adoption_type": a_type,
        "pub_year": y,
    }


def extract_links_from_list(html: str) -> List[str]:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    links = []
    for a in soup.find_all("a", href=True):
        t = a.get_text(strip=True)
        href = a["href"]
        if re.search(r"(GB/T?\s*\d{1,6}(?:\.\d+)?[-–—]\d{4})", t) or "详细" in t or "详情" in t or "GB" in t:
            if href.startswith("http"):
                links.append(href)
            else:
                if href.startswith("/"):
                    links.append("https://std.samr.gov.cn" + href)
                else:
                    links.append("https://std.samr.gov.cn/" + href.lstrip("./"))
    return list(dict.fromkeys(links))


def crawl_list_pages(seeds: Optional[Iterable[str]] = None, years: Optional[Tuple[int, int]] = None, max_pages: int = 5, delay: float = 0.8) -> List[Dict]:
    results = []
    visited = set()
    seeds_list = list(seeds) if seeds else [
        "https://std.samr.gov.cn/gb/search",
        "https://std.samr.gov.cn/gg",
        "https://openstd.samr.gov.cn/bzgk/gb/index"
    ]
    for s in seeds_list:
        try:
            html = fetch_html(s, delay=delay)
        except:
            continue
        links = extract_links_from_list(html)
        for link in links:
            if link in visited:
                continue
            visited.add(link)
            try:
                dhtml = fetch_html(link, delay=delay)
            except:
                continue
            meta = parse_detail_page(dhtml)
            if years and meta.get("pub_year"):
                y = int(meta["pub_year"])
                if y < years[0] or y > years[1]:
                    pass
                else:
                    results.append(meta)
            else:
                results.append(meta)
    return results


def crawl_and_save_standards(seeds: Optional[Iterable[str]] = None, years: Optional[Tuple[int, int]] = None, max_pages: int = 5, delay: float = 0.8) -> Path:
    import pandas as pd
    rows = crawl_list_pages(seeds=seeds, years=years, max_pages=max_pages, delay=delay)
    for r in rows:
        w = adoption_weight(r.get("adoption_type"))
        r["adoption_weight"] = w
    df = pd.DataFrame(rows)
    out = dataset_dir() / "standards_adoption_raw.csv"
    df.to_csv(out, index=False)
    try:
        cnt = len(df) if isinstance(df, pd.DataFrame) else 0
        ok = df.dropna(subset=["std_code"]).shape[0] if cnt else 0
        print(f"标准采集完成：共解析 {cnt} 条，含标准号 {ok} 条，已保存到 {out}")
    except Exception:
        pass
    return out
