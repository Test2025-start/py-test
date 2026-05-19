---
name: lineage-web-optimizer
description: 优化SQL血缘分析Web工具，支持物理表提取、CTE过滤、单层与递归分析、目录或全盘扫描、历史记忆与联想。用于用户提出血缘工具功能增强、解析准确率提升或交互体验优化时。
---

# Lineage Web Optimizer

## 目标

在现有 Python 血缘分析项目中，快速完成以下类型需求：

- SQL 解析准确率优化（特别是 CTE 误报与物理表识别）。
- 交互式页面能力增强（单表/多表输入、扫描范围选择、结果可读性）。
- 分析模式增强（单层上游 vs 递归上游）。
- 历史记忆与联想体验增强（输入历史、候选推荐、复用上次参数）。

## 执行步骤

1. 先定位核心文件：[tools/lineage/lineage_analyzer.py](../../tools/lineage/lineage_analyzer.py) 与 [tools/lineage/lineage_web_app.py](../../tools/lineage/lineage_web_app.py)。
2. 确认 SQL 抽取规则是否只提取 `库.表`（或更深层级）格式。
3. 明确区分两种分析模式：
   - 单层：只看直接上游。
   - 递归：层级遍历所有上游并去重防环。
4. 对扫描范围提供显式选项：
   - 指定目录；
   - 全盘搜索（可多盘符选择，并提示耗时）。
5. 维护历史输入能力：
   - 从本地历史文件加载；
   - 写回去重后历史；
   - 在界面提供联想选择。
6. 修改后进行最小验证：
   - 用包含 CTE 的 SQL 验证不误提取；
   - 用 `db.table` 验证能正确建依赖；
   - 验证单层与递归结果差异正确。

## 输出要求

- 变更说明必须包含：
  - 改动文件路径；
  - 解析规则变化点；
  - 用户可直接执行的启动命令；
  - 至少一个验证示例（输入表 + 预期关系）。

## 默认命令

```powershell
cd <仓库根>
$env:PYTHONPATH = (Get-Location).Path
py -m streamlit run tools\lineage\lineage_web_app.py
```
或运行仓库根目录的 `start_lineage_web.bat`。

## 注意事项

- 不要把 CTE 名、别名、函数名识别成物理表。
- 对大目录/全盘扫描，优先保证可用性与反馈信息。
- 在不影响现有功能的前提下做兼容性修改。
