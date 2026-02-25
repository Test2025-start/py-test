import requests
from bs4 import BeautifulSoup


def main():
    print("脚本开始运行...", flush=True)
    # 1. 要爬的目标网址
    url = "https://quotes.toscrape.com/"

    # 2. 发请求，把网页拿回来
    resp = requests.get(url)
    html = resp.text

    # 3. 用 BS4 解析网页
    soup = BeautifulSoup(html, "html.parser")
    quote_elements = soup.select(".quote span.text")

    # 4. 把结果一个个打印出来（flush=True 让终端立刻显示）
    for i, q in enumerate(quote_elements, start=1):
        print(i, q.get_text(strip=True), flush=True)


if __name__ == "__main__":
    main()