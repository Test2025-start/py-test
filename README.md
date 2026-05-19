# py-test

多工具实验仓库。业务代码放在子目录（`tools/`、`image_to_excel/`、`watermark_tool/` 等）；仓库根目录只保留 `README.md` 和少量启动脚本。

## 快速启动

### 血缘分析工具（推荐）

**双击 `start_lineage.bat` 即可启动**，无需安装 Python 或任何依赖。

首次运行时会自动构建 exe（需要 Python 环境），之后直接使用已构建好的 `dist/LineageWeb.exe`。

启动后自动打开浏览器访问 http://localhost:8501

### 手动重新构建

如果需要重新构建 exe：

```bat
tools\lineage\build.bat
```

或：

```bash
py tools\lineage\build.py
```

构建产物：`dist/LineageWeb.exe`（约 50MB，单个文件，可直接分发）

---

## 工具清单

| 工具 | 路径 | 说明 |
|------|------|------|
| **血缘分析 Web** | `tools/lineage/` | 数据表血缘关系分析与可视化（Streamlit） |
| **图片转 Excel** | `image_to_excel/` | 批量导入图片到 Excel 单元格 |
| **水印工具** | `watermark_tool/` | 批量添加/去除图片水印 |
| **文件搬运** | `tools/fileops/` | 按清单批量移动文件 |
| **爬虫示例** | `tools/crawler/` | 网页爬取示例 |

## 目录结构

```
py-test/
  start_lineage.bat       # 一键启动血缘分析（双击即用）
  dist/
    LineageWeb.exe        # 血缘分析独立可执行文件
    ImageToExcel.exe      # 图片转Excel工具
  tools/
    lineage/              # 血缘分析核心代码 + 构建脚本
    fileops/              # 文件操作工具
    crawler/              # 爬虫示例
  image_to_excel/         # 图片转Excel（独立子项目）
  watermark_tool/         # 水印工具（独立子项目）
  docs/                   # 项目文档
  _archived/              # 已归档的旧文件
```

## 分发说明

`dist/LineageWeb.exe` 是独立的可执行文件：
- 接收者无需安装 Python、Streamlit 或任何依赖
- 双击即可运行
- Windows x64 系统
