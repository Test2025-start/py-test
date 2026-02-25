# -*- coding: utf-8 -*-
"""
爬虫实战：换一个网站爬（复用 fetch_page）
从小白到精英 · 第 2 步：同一套“请求逻辑”，不同“解析逻辑”
"""
from pathlib import Path

# 直接复用 crawler_demo 里的请求和存盘函数
from crawler_demo import fetch_page, save_to_csv, save_to_excel
from bs4 import BeautifulSoup


def parse_books_page(html: str) -> list[dict]:
    """
    解析 books.toscrape.com 一页：书名、价格、是否有货。
    选择器需要根据实际网页结构调整（F12 看元素）。
    """
    soup = BeautifulSoup(html, "html.parser")
    result = []
    for article in soup.select("article.product_pod"):
        title_el = article.select_one("h3 a")
        price_el = article.select_one("p.price_color")
        stock_el = article.select_one("p.availability")
        result.append({
            "title": title_el.get_text(strip=True) if title_el else "",
            "price": price_el.get_text(strip=True) if price_el else "",
            "in_stock": stock_el.get_text(strip=True) if stock_el else "",
        })
    return result


def main():
    print("脚本开始运行（其他网站示例）...", flush=True)
    url = "https://books.toscrape.com/"
    out_dir = Path(__file__).resolve().parent / "crawler_output"

    try:
        print("请求网页...", flush=True)
        html = fetch_page(url)
        print("解析书籍列表...", flush=True)
        books = parse_books_page(html)
        print(f"本页共 {len(books)} 本书。", flush=True)
        if books:
            for i, row in enumerate(books[:5], start=1):
                print(f"  {i}. {row['title']} | {row['price']} | {row['in_stock']}", flush=True)
            save_to_csv(books, out_dir / "books.csv")
            save_to_excel(books, out_dir / "books.xlsx")
    except Exception as e:
        print(f"出错: {e}", flush=True)
        raise


if __name__ == "__main__":
    main()
