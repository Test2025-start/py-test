#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
血缘分析可视化工具（Web 交互界面）

功能特性：
- 交互式网页界面（基于 Streamlit）
- 支持输入单个或多个表名进行血缘分析
- 支持指定扫描目录；若不指定，则可选择对整机多个磁盘进行全局扫描
- 支持只查看当前表的一层上游（单任务）或递归所有上游任务
- 记忆历史输入的表名，并提供联想/下拉选择
"""

import os
import hashlib
from typing import List, Dict, Set, Optional

import streamlit as st

from lineage_analyzer import LineageAnalyzer


HISTORY_FILE = os.path.join(os.path.expanduser("~"), ".table_search_history")
TASK_HISTORY_FILE = os.path.join(os.path.expanduser("~"), ".task_search_history")


def load_history() -> List[str]:
    """从本地历史文件中加载表名历史记录"""
    history: List[str] = []
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        history.append(line)
        except Exception:
            pass
    return history


def save_history(history: List[str]) -> None:
    """保存表名历史记录（去重 & 截断）"""
    try:
        unique_history: List[str] = []
        seen: Set[str] = set()
        for table in reversed(history):
            if table not in seen:
                seen.add(table)
                unique_history.insert(0, table)

        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            for table in unique_history[-100:]:
                f.write(table + "\n")
    except Exception:
        pass


def load_task_history() -> List[str]:
    """从本地历史文件中加载任务名历史记录"""
    history: List[str] = []
    if os.path.exists(TASK_HISTORY_FILE):
        try:
            with open(TASK_HISTORY_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        history.append(line)
        except Exception:
            pass
    return history


def save_task_history(history: List[str]) -> None:
    """保存任务名历史记录（去重 & 截断）"""
    try:
        unique_history: List[str] = []
        seen: Set[str] = set()
        for task in reversed(history):
            if task not in seen:
                seen.add(task)
                unique_history.insert(0, task)

        with open(TASK_HISTORY_FILE, "w", encoding="utf-8") as f:
            for task in unique_history[-100:]:
                f.write(task + "\n")
    except Exception:
        pass


def detect_drives() -> List[str]:
    """检测当前机器上可用的盘符（Windows 环境）"""
    drives: List[str] = []
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        path = f"{letter}:\\"
        if os.path.exists(path):
            drives.append(path)
    return drives


def scan_with_multiple_roots(
    roots: List[str],
    *,
    max_workers: int = 8,
    max_file_size_mb: float = 10.0,
    extensions: Optional[List[str]] = None,
) -> LineageAnalyzer:
    """
    在多个起始目录上扫描 SQL / HQL / JSON 血缘配置，并合并结果。

    返回合并后的 LineageAnalyzer 实例。
    """
    agg = LineageAnalyzer(".")  # 聚合用，不直接扫描

    for root in roots:
        analyzer = LineageAnalyzer(root)
        analyzer.scan_project(
            extensions=extensions,
            max_workers=max_workers,
            max_file_size_mb=max_file_size_mb,
        )

        # 合并表依赖
        for target, sources in analyzer.table_dependencies.items():
            agg.table_dependencies[target].update(sources)

        # 合并任务
        for table, tasks in analyzer.table_tasks.items():
            agg.table_tasks[table].extend(tasks)

        # 合并任务 -> 表映射
        for task, targets in getattr(analyzer, "task_targets", {}).items():
            agg.task_targets[task].update(targets)
        for task, sources in getattr(analyzer, "task_sources", {}).items():
            agg.task_sources[task].update(sources)
        agg.all_tasks.update(getattr(analyzer, "all_tasks", set()))
        # 合并任务别名索引（支持短任务名解析）
        for alias, fulls in getattr(analyzer, "task_aliases", {}).items():
            agg.task_aliases[alias].update(fulls)

        # 合并所有表集合
        agg.all_tables.update(analyzer.all_tables)

    return agg


def _roots_cache_key(roots: List[str]) -> str:
    normalized = "|".join([os.path.abspath(r) for r in roots])
    return hashlib.md5(normalized.encode("utf-8")).hexdigest()


@st.cache_resource(show_spinner=False)
def cached_scan(
    roots_key: str,
    roots: tuple,
    max_workers: int,
    max_file_size_mb: float,
    extensions: tuple,
) -> LineageAnalyzer:
    return scan_with_multiple_roots(
        list(roots),
        max_workers=max_workers,
        max_file_size_mb=max_file_size_mb,
        extensions=list(extensions) if extensions else None,
    )


def main():
    st.set_page_config(page_title="血缘分析工具（Web）", layout="wide")

    st.title("血缘分析工具（Web 交互版）")
    st.write(
        "支持多表血缘分析、目录/全盘扫描、单层或递归上游，并带有历史记忆与表名联想功能。"
    )

    # --------- 扫描范围设置 ---------
    st.sidebar.header("扫描范围设置")

    scan_mode = st.sidebar.radio(
        "扫描模式",
        ["指定目录", "全盘搜索（可能较慢）"],
        index=0,
    )

    roots: List[str] = []

    if scan_mode == "指定目录":
        dir_input = st.sidebar.text_input(
            "目录路径（例如：D:\\Git\\bigdata-operation-cost）",
            value="D:\\Git",
            help="留空时默认使用当前运行目录。",
        )
        if dir_input.strip():
            roots = [dir_input.strip()]
        else:
            roots = [os.getcwd()]
    else:
        all_drives = detect_drives()
        default_drives = [d for d in all_drives if d[0].upper() in ("D", "E")] or all_drives
        selected_drives = st.sidebar.multiselect(
            "选择要扫描的磁盘/根目录（越多越慢）",
            options=all_drives,
            default=default_drives,
        )
        roots = selected_drives or all_drives
        st.sidebar.warning("全盘扫描可能耗时较长，建议尽量缩小范围。")

    # --------- 扫描按钮 & 缓存结果 ---------
    if "scan_roots" not in st.session_state:
        st.session_state["scan_roots"] = None
    if "analyzer" not in st.session_state:
        st.session_state["analyzer"] = None

    st.sidebar.subheader("扫描性能设置")
    use_cache = st.sidebar.checkbox("使用扫描缓存（推荐）", value=True, help="同一目录二次进入可直接复用上次扫描结果。")
    sql_only = st.sidebar.checkbox("只扫描 .sql（最快）", value=False, help="勾选后仅扫描/解析 .sql 文件，跳过 .hql/.json/.job/.sh。")
    max_file_size_mb = st.sidebar.number_input(
        "跳过超大文件（MB）",
        min_value=1.0,
        max_value=200.0,
        value=10.0,
        step=1.0,
        help="SQL/HQL/JSON 单文件超过该大小会被跳过，以避免极慢文件拖垮扫描。",
    )
    max_workers = st.sidebar.number_input(
        "并发解析线程数",
        min_value=1,
        max_value=64,
        value=8,
        step=1,
        help="IO/文本解析为主，适当提高可明显加速；过大可能导致磁盘抖动。",
    )

    col_scan1, col_scan2 = st.sidebar.columns(2)
    with col_scan1:
        start_scan = st.button("开始扫描")
    with col_scan2:
        force_rescan = st.button("强制重扫")

    if force_rescan:
        cached_scan.clear()
        st.session_state["scan_roots"] = None
        st.session_state["analyzer"] = None
        st.sidebar.success("已清空缓存，下次将重新扫描。")

    if start_scan:
        roots_key = _roots_cache_key(roots)
        with st.spinner("正在扫描指定范围内的 SQL / HQL / JSON 文件，请稍候……"):
            extensions = [".sql"] if sql_only else None
            if use_cache:
                analyzer = cached_scan(
                    roots_key,
                    tuple(roots),
                    int(max_workers),
                    float(max_file_size_mb),
                    tuple(extensions or []),
                )
            else:
                analyzer = scan_with_multiple_roots(
                    roots,
                    max_workers=int(max_workers),
                    max_file_size_mb=float(max_file_size_mb),
                    extensions=extensions,
                )
            st.session_state["scan_roots"] = roots
            st.session_state["analyzer"] = analyzer
        st.success(
            f"扫描完成，共发现 {len(st.session_state['analyzer'].all_tables)} 张表、"
            f"{len(getattr(st.session_state['analyzer'], 'all_tasks', set()))} 个任务。"
        )

    analyzer: LineageAnalyzer = st.session_state.get("analyzer")
    if analyzer is None:
        st.info("请先在左侧选择扫描范围并点击“开始扫描”。")
        return

    # --------- 历史记录 & 输入 ---------
    st.header("血缘分析参数")

    query_type = st.radio(
        "查询类型",
        ["按表名", "按任务名"],
        index=0,
        horizontal=True,
    )

    if query_type == "按表名":
        st.sidebar.header("表名历史与联想")
        history = load_history()

        if history:
            st.sidebar.write("最近使用表名：")
            st.sidebar.write(", ".join(history[-10:]))
        else:
            st.sidebar.write("暂无历史记录。")

    col1, col2 = st.columns(2)

    with col1:
        if query_type == "按表名":
            manual_tables = st.text_input(
                "输入要分析的表名（多个用英文逗号分隔）",
                value="",
                help="例如：dws_pms.insert_abs, dwd_pms.xxx",
            )
        else:
            manual_task = st.text_input(
                "输入要分析的任务名（支持 SQL/HQL 相对路径或 lineage JSON task.name）",
                value="",
                help="例如：ods/jobs/xxx.sql 或 配置里的任务名称",
            )

    with col2:
        if query_type == "按表名":
            filter_kw = st.text_input("表名关键字过滤（可选）", value="", help="表很多时建议先过滤再选择。")
            filter_kw_l = filter_kw.strip().lower()
            all_table_options = sorted(analyzer.all_tables.union(history))
            if filter_kw_l:
                all_table_options = [t for t in all_table_options if filter_kw_l in t.lower()]
            # 限制展示数量，避免 Streamlit 大列表渲染过慢
            if len(all_table_options) > 5000:
                st.info(f"匹配到 {len(all_table_options)} 张表，仅展示前 5000 条；请继续缩小关键字。")
                all_table_options = all_table_options[:5000]
            selected_tables = st.multiselect(
                "从历史/已发现的表中选择",
                options=all_table_options,
                default=[],
                help="支持联想选择，开始输入即可过滤。",
            )
        else:
            task_history = load_task_history()
            st.sidebar.header("任务名历史与联想")
            if task_history:
                st.sidebar.write("最近使用任务名：")
                st.sidebar.write(", ".join(task_history[-10:]))
            else:
                st.sidebar.write("暂无历史记录。")

            selected_task = st.selectbox(
                "从历史/已发现的任务中选择",
                options=[""] + sorted(set(task_history).union(getattr(analyzer, "all_tasks", set()))),
                index=0,
                help="支持下拉选择；也可以在左侧手工输入更精确的任务名。",
            )

    mode = st.radio(
        "上游分析模式",
        ["仅当前任务", "递归所有上游任务"],
        index=1,
    )

    analyze_button = st.button("开始分析")

    if not analyze_button:
        return

    # --------- 按表名 ---------
    if query_type == "按表名":
        input_tables: List[str] = []

        if manual_tables.strip():
            for t in manual_tables.split(","):
                t = t.strip()
                if t:
                    input_tables.append(t.lower())

        for t in selected_tables:
            if t:
                input_tables.append(t.lower())

        input_tables = sorted(set(input_tables))

        if not input_tables:
            st.warning("请至少输入或选择一个表名。")
            return

        new_history = history + input_tables
        save_history(new_history)

        st.subheader("分析结果")

        for table in input_tables:
            with st.expander(f"表：{table}", expanded=True):
                tasks = analyzer.table_tasks.get(table, [])
                st.markdown("**对应任务文件：**")
                if tasks:
                    for task in tasks:
                        st.write(f"- `{task}`")
                else:
                    st.write("无对应任务。")

                direct_sources = sorted(analyzer.table_dependencies.get(table, set()))
                st.markdown("**直接上游表（当前任务的一层来源）：**")
                if direct_sources:
                    st.text("\n".join(direct_sources))
                else:
                    st.write("未发现直接上游表。")

                if mode == "递归所有上游任务":
                    upstream = analyzer.get_upstream_tables(table)
                else:
                    upstream = {
                        src: {
                            "level": 1,
                            "tasks": analyzer.table_tasks.get(src, []),
                            "downstream": [table],
                        }
                        for src in direct_sources
                    }

                st.markdown("**上游血缘树：**")
                if upstream:
                    by_level: Dict[int, List[str]] = {}
                    for tbl, info in upstream.items():
                        level = info.get("level", 1)
                        by_level.setdefault(level, []).append(tbl)

                    for level in sorted(by_level.keys()):
                        st.markdown(f"- 第 {level} 层：")
                        for tbl in sorted(by_level[level]):
                            t_tasks = analyzer.table_tasks.get(tbl, [])
                            task_str = ", ".join(t_tasks) if t_tasks else "无对应任务"
                            st.write(f"  - {tbl}  （任务：{task_str}）")
                    st.write(f"共 {len(upstream)} 张上游表。")
                else:
                    st.write("未找到上游血缘。")

        return

    # --------- 按任务名 ---------
    user_task_input = (manual_task or "").strip() or (selected_task or "").strip()
    if not user_task_input:
        st.warning("请至少输入或选择一个任务名。")
        return

    # 支持短任务名：先解析别名/模糊匹配
    resolved = analyzer.resolve_task_names(user_task_input)
    # 按你的要求：输入任务名时只找 .sql
    resolved = [t for t in resolved if str(t).lower().endswith(".sql")]
    if not resolved:
        known_tasks = sorted(getattr(analyzer, "all_tasks", set()))
        st.warning(
            "未找到该任务名。常见原因：扫描范围不包含该任务文件；或你输入的是调度 job 名而非文件名/lineage 配置 name。"
        )
        st.write(f"当前扫描已发现任务数：{len(known_tasks)}")

        kw = st.text_input("用关键字搜索已发现的任务（支持模糊包含）", value=user_task_input.strip())
        kw_l = (kw or "").strip().lower()
        matches = [t for t in known_tasks if str(t).lower().endswith(".sql")]
        matches = [t for t in matches if kw_l and kw_l in str(t).lower()] if kw_l else []

        if matches:
            pick = st.selectbox("搜索到的任务候选", options=matches[:200], index=0)
            if st.button("用该候选任务继续分析"):
                task_name = pick
                save_task_history(load_task_history() + [task_name])
                recursive = mode == "递归所有上游任务"
                task_result = analyzer.analyze_task_lineage(task_name, recursive_upstream_tasks=recursive)
                st.subheader("分析结果")
                with st.expander(f"任务：{task_name}", expanded=True):
                    st.markdown("**当前任务产出表（下游表）：**")
                    cur_targets = task_result.get("current", {}).get("targets", [])
                    st.text("\n".join(cur_targets) if cur_targets else "未识别到产出表。")

                    st.markdown("**当前任务依赖表（上游表）：**")
                    cur_sources = task_result.get("current", {}).get("sources", [])
                    st.text("\n".join(cur_sources) if cur_sources else "未识别到依赖表。")

                    if recursive:
                        upstream_tasks = task_result.get("upstream_tasks", {}) or {}
                        st.markdown("**上游任务树（递归）：**")
                        if not upstream_tasks:
                            st.write("未找到上游任务。")
                        else:
                            by_level: Dict[int, List[str]] = {}
                            for tname, info in upstream_tasks.items():
                                level = info.get("level", 1)
                                by_level.setdefault(level, []).append(tname)
                            for level in sorted(by_level.keys()):
                                st.markdown(f"- 第 {level} 层：")
                                for tname in sorted(by_level[level]):
                                    info = upstream_tasks.get(tname, {})
                                    t_targets = info.get("targets", [])
                                    t_sources = info.get("sources", [])
                                    st.write(f"  - `{tname}`")
                                    st.write(f"    - 产出表：{', '.join(t_targets) if t_targets else '无'}")
                                    st.write(f"    - 依赖表：{', '.join(t_sources) if t_sources else '无'}")
                            st.write(f"共 {task_result.get('upstream_task_count', 0)} 个上游任务。")
                return
        else:
            st.write("在已发现任务中未搜索到匹配项。请扩大扫描目录（尽量指到具体项目根目录），或降低“跳过超大文件（MB）”限制后重扫。")
        return

    task_name = resolved[0]
    if len(resolved) > 1:
        st.info(f"匹配到多个任务（{len(resolved)} 个），请选择你要分析的具体任务。")
        task_name = st.selectbox("匹配到的任务候选", options=resolved, index=0)

    save_task_history(load_task_history() + [task_name])

    recursive = mode == "递归所有上游任务"
    task_result = analyzer.analyze_task_lineage(task_name, recursive_upstream_tasks=recursive)

    st.subheader("分析结果")
    with st.expander(f"任务：{task_name}", expanded=True):
        st.markdown("**当前任务产出表（下游表）：**")
        cur_targets = task_result.get("current", {}).get("targets", [])
        if cur_targets:
            st.text("\n".join(cur_targets))
        else:
            st.write("未识别到该任务产出表（可能任务名不匹配，或该任务未包含 INSERT/CTAS/lineage 配置）。")

        st.markdown("**当前任务依赖表（上游表）：**")
        cur_sources = task_result.get("current", {}).get("sources", [])
        if cur_sources:
            st.text("\n".join(cur_sources))
        else:
            st.write("未识别到该任务依赖表。")

        if recursive:
            upstream_tasks = task_result.get("upstream_tasks", {}) or {}
            st.markdown("**上游任务树（递归）：**")
            if not upstream_tasks:
                st.write("未找到上游任务。")
                return

            by_level: Dict[int, List[str]] = {}
            for tname, info in upstream_tasks.items():
                level = info.get("level", 1)
                by_level.setdefault(level, []).append(tname)

            for level in sorted(by_level.keys()):
                st.markdown(f"- 第 {level} 层：")
                for tname in sorted(by_level[level]):
                    info = upstream_tasks.get(tname, {})
                    t_targets = info.get("targets", [])
                    t_sources = info.get("sources", [])
                    st.write(f"  - `{tname}`")
                    st.write(f"    - 产出表：{', '.join(t_targets) if t_targets else '无'}")
                    st.write(f"    - 依赖表：{', '.join(t_sources) if t_sources else '无'}")
            st.write(f"共 {task_result.get('upstream_task_count', 0)} 个上游任务。")


if __name__ == "__main__":
    main()

