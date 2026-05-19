# 项目目录整理说明

## 目录约定（全仓治理）

| 区域 | 用途 |
|------|------|
| 仓库根 | `README.md`、`.gitignore`、跨工具启动脚本（如 `start_lineage_web.bat`、`start_lineage.bat`、`silent_lineage_web.vbs`），**不放**各工具的业务 `.py` 与 `.spec` |
| `tools/` | 可复用工具包：`tools/lineage`、`tools/fileops`、`tools/crawler` |
| `image_to_excel/` | 图片转 Excel 应用及 `dev/` 开发脚本、`ImageToExcel.spec` |
| `watermark_tool/` | 水印 CLI/GUI 及可选 `WatermarkTool*.spec` |
| `watermark_tool/`、`image_to_excel/` | 各自子项目 README、构建脚本 |
| `legacy/` | 旧版入口与脚本，仅供参考 |
| `sandbox/` | 试验代码、模板（如 `sandbox/demos/`） |
| `docs/` | 项目文档 |
| `release/`、`dist/`、`build/` | 构建产物（建议不入库） |

## 血缘工具

- 实现：[tools/lineage/lineage_analyzer.py](../tools/lineage/lineage_analyzer.py)、[tools/lineage/lineage_web_app.py](../tools/lineage/lineage_web_app.py)
- 打包：[tools/lineage/launcher.py](../tools/lineage/launcher.py)、[tools/lineage/lineage_web.spec](../tools/lineage/lineage_web.spec)、[tools/lineage/build_exe.ps1](../tools/lineage/build_exe.ps1)
- 示例：[tools/lineage/examples/lineage_config.json](../tools/lineage/examples/lineage_config.json)
- 启动：仓库根 [start_lineage_web.bat](../start_lineage_web.bat)、[start_lineage.bat](../start_lineage.bat)（`PYTHONPATH` + `py`/`python` 回退、`streamlit run ...` 或优先 `dist\LineageWeb\LineageWeb.exe` 且 `start /D` 正确工作目录）。**勿运行** `build\lineage_web_pyi\` 下中间产物；打包脚本 [build_exe.ps1](../tools/lineage/build_exe.ps1) 在仓库根调用 PyInstaller 并校验 `dist\LineageWeb\LineageWeb.exe`。

## 文件搬运

- 实现：[tools/fileops/move_files.py](../tools/fileops/move_files.py)、[tools/fileops/move_files_new.py](../tools/fileops/move_files_new.py)
- 示例清单：[tools/fileops/examples/file_list.txt](../tools/fileops/examples/file_list.txt)
- 运行：`py -m tools.fileops.move_files ...`（在仓库根执行）

## 其它

- 爬虫：[tools/crawler/](../tools/crawler/)
- 历史脚本：[legacy/](../legacy/)

## 已移除的根目录冗余（改为上述路径）

- 根目录 `lineage_*.py`、`move_files*.py` 薄封装已删除，请使用 `py -m tools....`。
- 根目录 `*.spec` 已迁至对应子项目目录。
- 根目录 `download_images.py` / `generate_images.py` / `test_image_to_excel.py` 迁至 `image_to_excel/dev/`。
- 根目录 `main.py`（IDE 模板）迁至 `sandbox/demos/jetbrains_template_main.py`。
