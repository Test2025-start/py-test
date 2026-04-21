# -*- coding: utf-8 -*-
"""
爬虫实战：名言站分页爬取 + 保存 CSV/Excel
从小白到精英 · 第 1 步：完整流程（请求 → 解析 → 分页 → 存盘）
"""
import csv
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

# ---------- 1. 请求：把网页 HTML 抓下来 ----------
def fetch_page(url: str) -> str:
    """请求 URL，返回网页 HTML 文本。"""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0 Safari/537.36"
        )
    }
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding
    return resp.text


# ---------- 2. 解析：从 HTML 里抽出结构化数据 ----------
def parse_quotes_page(html: str) -> list[dict]:
    """
    解析一页 HTML，返回 [{"quote": "名言", "author": "作者"}, ...]
    """
    soup = BeautifulSoup(html, "html.parser")
    result = []
    for div in soup.select("div.quote"):
        quote = div.select_one("span.text")
        author = div.select_one("small.author")
        result.append({
            "quote": quote.get_text(strip=True) if quote else "",
            "author": author.get_text(strip=True) if author else "",
        })
    return result


# ---------- 3. 分页：循环抓取多页 ----------
def crawl_all_pages(base_url: str, max_pages: int = 5) -> list[dict]:
    """
    爬取多页。base_url 如 https://quotes.toscrape.com/
    第 1 页是 base_url，第 2 页是 base_url + page/2/，以此类推。
    """
    all_quotes = []
    for page in range(1, max_pages + 1):
        if page == 1:
            url = base_url.rstrip("/") + "/"
        else:
            url = base_url.rstrip("/") + f"/page/{page}/"
        print(f"  正在抓取第 {page} 页: {url}", flush=True)
        try:
            html = fetch_page(url)
            rows = parse_quotes_page(html)
            if not rows:
                print(f"  第 {page} 页没有数据，停止分页。", flush=True)
                break
            all_quotes.extend(rows)
            time.sleep(0.5)  # 礼貌爬虫：间隔 0.5 秒再请求下一页
        except Exception as e:
            print(f"  第 {page} 页出错: {e}", flush=True)
            break
    return all_quotes


# ---------- 4. 存盘：CSV（Python 自带，无需安装） ----------
def save_to_csv(data: list[dict], filepath: str | Path) -> None:
    """把 list[dict] 保存为 CSV 文件。"""
    if not data:
        print("没有数据，跳过保存 CSV。", flush=True)
        return
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(data[0].keys())
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)
    print(f"已保存 CSV: {path.absolute()}", flush=True)


# ---------- 5. 存盘：Excel（需要安装 openpyxl） ----------
def save_to_excel(data: list[dict], filepath: str | Path) -> None:
    """把 list[dict] 保存为 Excel 文件。"""
    if not data:
        print("没有数据，跳过保存 Excel。", flush=True)
        return
    try:
        import openpyxl
    except ImportError:
        print("未安装 openpyxl，跳过 Excel。请运行: pip install openpyxl", flush=True)
        return
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "名言"
    keys = list(data[0].keys())
    ws.append(keys)
    for row in data:
        ws.append([row.get(k, "") for k in keys])
    wb.save(path)
    print(f"已保存 Excel: {path.absolute()}", flush=True)


# ---------- 主流程 ----------
def main():
    print("脚本开始运行...", flush=True)
    base_url = "https://quotes.toscrape.com/"
    max_pages = 5  # 最多抓 5 页，可改
    out_dir = Path(__file__).resolve().parent / "crawler_output"

    try:
        print("开始分页抓取...", flush=True)
        all_quotes = crawl_all_pages(base_url, max_pages=max_pages)
        print(f"共抓到 {len(all_quotes)} 条名言。", flush=True)

        if all_quotes:
            print("前 3 条预览：", flush=True)
            for i, row in enumerate(all_quotes[:3], start=1):
                print(f"  {i}. [{row['author']}] {row['quote'][:50]}...", flush=True)
            save_to_csv(all_quotes, out_dir / "quotes.csv")
            save_to_excel(all_quotes, out_dir / "quotes.xlsx")
    except Exception as e:
        print(f"出错: {e}", flush=True)
        raise


if __name__ == "__main__":
    main()
