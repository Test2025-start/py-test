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
from typing import List, Dict, Set

import streamlit as st

from lineage_analyzer import LineageAnalyzer


HISTORY_FILE = os.path.join(os.path.expanduser("~"), ".table_search_history")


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


def detect_drives() -> List[str]:
    """检测当前机器上可用的盘符（Windows 环境）"""
    drives: List[str] = []
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        path = f"{letter}:\\"
        if os.path.exists(path):
            drives.append(path)
    return drives


def scan_with_multiple_roots(roots: List[str]) -> LineageAnalyzer:
    """
    在多个起始目录上扫描 SQL / HQL / JSON 血缘配置，并合并结果。

    返回合并后的 LineageAnalyzer 实例。
    """
    agg = LineageAnalyzer(".")  # 聚合用，不直接扫描

    for root in roots:
        analyzer = LineageAnalyzer(root)
        analyzer.scan_project()

        # 合并表依赖
        for target, sources in analyzer.table_dependencies.items():
            agg.table_dependencies[target].update(sources)

        # 合并任务
        for table, tasks in analyzer.table_tasks.items():
            agg.table_tasks[table].extend(tasks)

        # 合并所有表集合
        agg.all_tables.update(analyzer.all_tables)

    return agg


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
            value="",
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

    if st.sidebar.button("开始扫描"):
        with st.spinner("正在扫描指定范围内的 SQL / HQL / JSON 文件，请稍候……"):
            analyzer = scan_with_multiple_roots(roots)
            st.session_state["scan_roots"] = roots
            st.session_state["analyzer"] = analyzer
        st.success(f"扫描完成，共发现 {len(st.session_state['analyzer'].all_tables)} 张表。")

    analyzer: LineageAnalyzer = st.session_state.get("analyzer")
    if analyzer is None:
        st.info("请先在左侧选择扫描范围并点击“开始扫描”。")
        return

    # --------- 历史记录 & 输入 ---------
    st.sidebar.header("表名历史与联想")
    history = load_history()

    if history:
        st.sidebar.write("最近使用表名：")
        st.sidebar.write(", ".join(history[-10:]))
    else:
        st.sidebar.write("暂无历史记录。")

    st.header("血缘分析参数")

    col1, col2 = st.columns(2)

    with col1:
        manual_tables = st.text_input(
            "输入要分析的表名（多个用英文逗号分隔）",
            value="",
            help="例如：dws_pms.insert_abs, dwd_pms.xxx",
        )

    with col2:
        selected_tables = st.multiselect(
            "从历史/已发现的表中选择",
            options=sorted(analyzer.all_tables.union(history)),
            default=[],
            help="支持联想选择，开始输入即可过滤。",
        )

    mode = st.radio(
        "上游分析模式",
        ["仅当前任务（一层上游）", "递归所有上游任务"],
        index=1,
    )

    analyze_button = st.button("开始分析")

    if not analyze_button:
        return

    # 计算最终表名列表
    input_tables: List[str] = []

    if manual_tables.strip():
        for t in manual_tables.split(","):
            t = t.strip()
            if t:
                input_tables.append(t.lower())

    for t in selected_tables:
        if t:
            input_tables.append(t.lower())

    # 去重
    input_tables = sorted(set(input_tables))

    if not input_tables:
        st.warning("请至少输入或选择一个表名。")
        return

    # 更新历史记录
    new_history = history + input_tables
    save_history(new_history)

    # --------- 展示分析结果 ---------
    st.subheader("分析结果")

    for table in input_tables:
        with st.expander(f"表：{table}", expanded=True):
            # 对应任务
            tasks = analyzer.table_tasks.get(table, [])
            st.markdown("**对应任务文件：**")
            if tasks:
                for task in tasks:
                    st.write(f"- `{task}`")
            else:
                st.write("无对应任务。")

            # 直接上游表（单任务）
            direct_sources = sorted(analyzer.table_dependencies.get(table, set()))
            st.markdown("**直接上游表（当前任务的一层来源）：**")
            if direct_sources:
                st.write(", ".join(direct_sources))
            else:
                st.write("未发现直接上游表。")

            # 递归上游表
            if mode == "递归所有上游任务":
                upstream = analyzer.get_upstream_tables(table)
            else:
                # 单层模式：只构造一层结果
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
                # 按层级分组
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


if __name__ == "__main__":
    main()

