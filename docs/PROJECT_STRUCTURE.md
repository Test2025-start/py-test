# 项目目录整理说明

当前已完成三轮整理：低风险归档 + 分层归类 + 工具域拆分。

## 已完成调整

- 文档归档到 `docs/`
  - `docs/CRAWLER_README.md`
  - `docs/path.md`
- 测试与样例归档到 `sandbox/`
  - `sandbox/tests/`：历史测试脚本与测试输出
  - `sandbox/samples/`：示例 SQL 文件

## 当前主目录分工

- 血缘工具入口（保留在根目录，保证命令不变）
  - `lineage_analyzer.py`（wrapper）
  - `lineage_web_app.py`（wrapper）
  - `start_lineage_web.bat`
  - `silent_lineage_web.vbs`
- 血缘工具实现（工具域拆分后）
  - `tools/lineage/lineage_analyzer.py`
  - `tools/lineage/lineage_web_app.py`
- 文件搬运入口（保留在根目录，保证命令不变）
  - `move_files.py`（wrapper）
  - `move_files_new.py`（wrapper）
- 文件搬运实现（工具域拆分后）
  - `tools/fileops/move_files.py`
  - `tools/fileops/move_files_new.py`
- 爬虫相关（已迁移）
  - `tools/crawler/crawler_demo.py`
  - `tools/crawler/crawler_demo_self.py`
  - `tools/crawler/crawler_other_site.py`
  - `tools/crawler/requirements_crawler.txt`
  - `tools/crawler/output/`
- 历史旧版脚本（已迁移）
  - `legacy/table_search_tool.py`
  - `legacy/table_lineage_search.py`
- 打包产物目录（建议后续忽略版本管理）
  - `build/`
  - `dist/`
  - `release/`

## 后续可选优化（未执行）

- 视情况将 `move_files_new.py` 与 `move_files.py` 合并，避免重复实现
