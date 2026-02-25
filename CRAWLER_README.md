# 爬虫学习路线：从小白到 Python 精英

## 一、环境准备

```bash
# 进入项目目录
cd D:\599663\tylaChoi\py-test

# 安装爬虫依赖
pip install -r requirements_crawler.txt
# 或单独安装
pip install requests beautifulsoup4 openpyxl
```

## 二、项目文件说明

| 文件 | 作用 |
|------|------|
| `crawler_demo.py` | **主爬虫**：名言站分页爬取 → 保存 CSV + Excel |
| `crawler_other_site.py` | **换站示例**：复用请求逻辑，爬书籍站并保存 |
| `crawler_output/` | 运行后生成的 CSV、Excel 输出目录 |

## 三、怎么运行

在终端（当前目录为项目根目录）执行：

```powershell
# 名言站：分页爬 5 页，保存 quotes.csv / quotes.xlsx
py crawler_demo.py

# 书籍站：爬一页书籍列表，保存 books.csv / books.xlsx
py crawler_other_site.py
```

## 四、学习路线（建议顺序）

1. **第 1 步：跑通主爬虫**
   - 运行 `py crawler_demo.py`，看终端输出和 `crawler_output/quotes.csv`。
   - 理解：`fetch_page` → `parse_quotes_page` → `crawl_all_pages` → `save_to_csv` / `save_to_excel`。

2. **第 2 步：改参数**
   - 在 `crawler_demo.py` 里把 `max_pages = 5` 改成 3 或 10，再运行，观察结果。
   - 理解分页 URL：第 1 页是 `/`，第 2 页是 `/page/2/`。

3. **第 3 步：换网站**
   - 运行 `py crawler_other_site.py`，看 `crawler_output/books.csv`。
   - 理解：同一个 `fetch_page`，不同的 `parse_xxx_page`，就能爬不同网站。

4. **第 4 步：自己加一个站**
   - 选一个你想爬的网页（建议先用 F12 看 HTML 结构）。
   - 新建 `crawler_my_site.py`，`from crawler_demo import fetch_page, save_to_csv`，自己写 `parse_my_page(html)`，再 `main()` 里调用并保存。

5. **进阶**
   - 异常重试（某页失败重试 3 次）。
   - 用 `concurrent.futures` 多线程/多进程加速（注意礼貌爬虫：控制并发和间隔）。
   - 用 Scrapy 做更大规模、可配置的爬虫。

## 五、常用概念速查

- **请求**：`requests.get(url, headers=..., timeout=...)`，拿到 HTML 字符串。
- **解析**：`BeautifulSoup(html, "html.parser")`，再用 `.select("CSS选择器")` 或 `.find()` 取元素。
- **分页**：根据网站规律拼 URL（如 `/page/2/`），循环请求、解析、合并结果。
- **存盘**：`csv.DictWriter` 写 CSV；`openpyxl` 写 Excel；也可用 `pandas.to_csv` / `to_excel`。

祝你早日成为 Py 精英。
