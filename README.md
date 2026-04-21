# py-test

当前仓库已按“核心工具 / 归档 / 模板”做了分层整理，建议从本 README 作为统一入口。

## 常用命令速查

血缘 Web 工具启动：

```powershell
cd D:\599663\tylaChoi\py-test
py -m streamlit run lineage_web_app.py
```

文件批量移动：

```powershell
cd D:\599663\tylaChoi\py-test
py move_files.py "D:\target_folder" "file_list.txt"
```

血缘核心脚本（命令行）：

```powershell
cd D:\599663\tylaChoi\py-test
py lineage_analyzer.py -p "D:\your_project_path" -t "db.table_name" -d upstream
```

## 1) 血缘分析工具（主入口）

核心文件：

- `lineage_analyzer.py`（兼容启动入口）
- `lineage_web_app.py`（兼容启动入口）
- `start_lineage_web.bat`（命令行启动脚本）
- `silent_lineage_web.vbs`（静默启动脚本）

实际实现文件：

- `tools/lineage/lineage_analyzer.py`
- `tools/lineage/lineage_web_app.py`

启动 Web 工具：

```powershell
cd D:\599663\tylaChoi\py-test
py -m streamlit run lineage_web_app.py
```

## 2) 文件搬运工具

核心文件：

- `move_files.py`（兼容启动入口）
- `move_files_new.py`（兼容启动入口）
- `file_list.txt`（示例清单）

实际实现文件：

- `tools/fileops/move_files.py`
- `tools/fileops/move_files_new.py`

运行示例：

```powershell
cd D:\599663\tylaChoi\py-test
py move_files.py "D:\target_folder" "file_list.txt"
```

## 3) 爬虫相关（已归档到 tools）

目录：

- `tools/crawler/`
  - `crawler_demo.py`
  - `crawler_demo_self.py`
  - `crawler_other_site.py`
  - `requirements_crawler.txt`
  - `output/`

## 4) 历史旧版脚本（legacy）

目录：

- `legacy/table_search_tool.py`
- `legacy/table_lineage_search.py`

说明：该目录保留旧实现，默认不再作为主入口。

## 5) 文档与模板

文档：

- `docs/PROJECT_STRUCTURE.md`（目录整理说明）
- `docs/CRAWLER_README.md`
- `docs/path.md`

Cursor 规则与技能：

- `.cursor/rules/sql-lineage-physical-table-only.mdc`
- `.cursor/skills/lineage-web-optimizer/SKILL.md`
- `.cursor/templates/rule-skill-templates/`（rule/skill 模板）

## 6) 说明

- 已新增 `.gitignore`，默认忽略 `build/`、`dist/`、`release/`、`__pycache__/` 等产物目录。
- 若后续继续重构，建议保持“根目录只放主入口，细分功能放子目录”的结构。
