#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
项目分析工具（Web 交互界面）

功能特性：
- 📊 表/任务血缘分析（原有功能）
- 🔗 Job 依赖检测与漏配补全（新增功能）
- 支持 SQL+Job 联合分析，检测漏配依赖并一键补全
"""

import os
import sys
import hashlib
from typing import List, Dict, Set, Optional

import streamlit as st

# ── 导入 LineageAnalyzer（兼容开发环境和 PyInstaller 打包环境）──
def _load_lineage_analyzer():
    """加载 LineageAnalyzer 类，支持多种运行模式"""
    # 模式1：开发环境的标准包导入
    if not getattr(sys, "frozen", False):
        try:
            from tools.lineage.lineage_analyzer import LineageAnalyzer
            return LineageAnalyzer
        except ImportError:
            pass
    
    # 模式2：PyInstaller 打包环境 —— 在 _MEIPASS 中查找
    meipass = getattr(sys, "_MEIPASS", None)
    
    # 尝试 A：从 _MEIPASS/tools/lineage/ 作为包导入
    if meipass:
        candidate_paths = [
            os.path.join(meipass, "tools", "lineage"),   # add-data 目标路径
            os.path.join(meipass, "lineage"),              # 如果直接放在根目录
            os.path.dirname(os.path.abspath(__file__)),   # 同目录（onedir 模式）
        ]
        
        for search_dir in candidate_paths:
            if not os.path.isdir(search_dir):
                continue
            analyzer_py = os.path.join(search_dir, "lineage_analyzer.py")
            if not os.path.isfile(analyzer_py):
                continue
            
            # 用 importlib 直接从文件路径加载
            import importlib.util
            spec = importlib.util.spec_from_file_location("lineage_analyzer", analyzer_py)
            mod = importlib.util.module_from_spec(spec)
            sys.modules["lineage_analyzer"] = mod
            spec.loader.exec_module(mod)
            return mod.LineageAnalyzer
    
    # 尝试 B：直接导入（当 lineage_analyzer 已在 sys.path 中时）
    try:
        from lineage_analyzer import LineageAnalyzer
        return LineageAnalyzer
    except ImportError:
        pass
    
    # 最终回退：尝试原始包导入
    from tools.lineage.lineage_analyzer import LineageAnalyzer
    return LineageAnalyzer


LineageAnalyzer = _load_lineage_analyzer()


# ── 导入 JobDependencyAnalyzer（兼容开发环境和 PyInstaller 打包环境）──
def _load_job_dependency_analyzer():
    """加载 JobDependencyAnalyzer 类，支持多种运行模式"""
    if not getattr(sys, "frozen", False):
        try:
            from tools.lineage.job_dependency_analyzer import JobDependencyAnalyzer
            return JobDependencyAnalyzer
        except ImportError:
            pass
    
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidate_paths = [
            os.path.join(meipass, "tools", "lineage"),
            os.path.join(meipass, "lineage"),
            os.path.dirname(os.path.abspath(__file__)),
        ]
        
        for search_dir in candidate_paths:
            if not os.path.isdir(search_dir):
                continue
            analyzer_py = os.path.join(search_dir, "job_dependency_analyzer.py")
            if not os.path.isfile(analyzer_py):
                continue
            
            import importlib.util
            spec = importlib.util.spec_from_file_location("job_dependency_analyzer", analyzer_py)
            mod = importlib.util.module_from_spec(spec)
            sys.modules["job_dependency_analyzer"] = mod
            spec.loader.exec_module(mod)
            return mod.JobDependencyAnalyzer
    
    try:
        from job_dependency_analyzer import JobDependencyAnalyzer
        return JobDependencyAnalyzer
    except ImportError:
        pass
    
    from tools.lineage.job_dependency_analyzer import JobDependencyAnalyzer
    return JobDependencyAnalyzer


JobDependencyAnalyzer = _load_job_dependency_analyzer()


HISTORY_FILE = os.path.join(os.path.expanduser("~"), ".table_search_history")
TASK_HISTORY_FILE = os.path.join(os.path.expanduser("~"), ".task_search_history")
JOB_HISTORY_FILE = os.path.join(os.path.expanduser("~"), ".job_search_history")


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


def load_job_history() -> List[str]:
    """从本地历史文件中加载 Job 任务名历史记录"""
    history: List[str] = []
    if os.path.exists(JOB_HISTORY_FILE):
        try:
            with open(JOB_HISTORY_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        history.append(line)
        except Exception:
            pass
    return history


def save_job_history(history: List[str]) -> None:
    """保存 Job 任务名历史记录（去重 & 截断）"""
    try:
        unique_history: List[str] = []
        seen: Set[str] = set()
        for job in reversed(history):
            if job not in seen:
                seen.add(job)
                unique_history.insert(0, job)

        with open(JOB_HISTORY_FILE, "w", encoding="utf-8") as f:
            for job in unique_history[-100:]:
                f.write(job + "\n")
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


@st.cache_resource(show_spinner=False)
def cached_job_scan(job_dir: str) -> JobDependencyAnalyzer:
    """缓存 Job 依赖扫描结果"""
    analyzer = JobDependencyAnalyzer(job_dir)
    analyzer.scan_project()
    return analyzer


@st.cache_resource(show_spinner=False)
def cached_lineage_scan(roots_key, roots, max_workers, max_file_size_mb):
    """缓存 SQL 血缘扫描结果（用于 Job 漏配检测）"""
    return scan_with_multiple_roots(
        list(roots),
        max_workers=max_workers,
        max_file_size_mb=max_file_size_mb,
        extensions=['.sql', '.hql', '.json'],
    )


def run_job_dependency_analysis():
    """Job 依赖检测功能界面 - 完整版"""
    st.header("Job 依赖检测")
    st.write("检测 Azkaban .job 文件的依赖配置，结合 **SQL 上游表分析** 发现漏配依赖")

    if "job_analyzer" not in st.session_state:
        st.session_state["job_analyzer"] = None
    if "job_scan_done" not in st.session_state:
        st.session_state["job_scan_done"] = False
    if "lineage_for_job" not in st.session_state:
        st.session_state["lineage_for_job"] = None

    # ── 扫描设置 ──
    st.subheader("扫描设置")
    col_dir, col_btn = st.columns([3, 1])

    with col_dir:
        job_scan_dir = st.text_input(
            "项目目录",
            value="D:\\Git",
            help="包含 .sql / .job / .sh 的 Azkaban 项目根目录"
        )

    with col_btn:
        st.write("")
        scan_clicked = st.button("🔍 扫描", use_container_width=True)

    if scan_clicked or st.session_state["job_scan_done"]:
        if scan_clicked:
            with st.spinner("正在扫描 .job 和 .sql 文件..."):
                # 同时扫描 job 文件和 sql 文件
                job_analyzer = cached_job_scan(job_scan_dir)
                lineage_analyzer = cached_lineage_scan(
                    _roots_cache_key([job_scan_dir]),
                    (job_scan_dir,),
                    max_workers=8,
                    max_file_size_mb=10.0,
                )
                st.session_state["job_analyzer"] = job_analyzer
                st.session_state["lineage_for_job"] = lineage_analyzer
                st.session_state["job_scan_done"] = True
            st.success(f"扫描完成: {len(job_analyzer.job_files)} 个 .job 文件, "
                     f"{len(lineage_analyzer.all_tables)} 张表")
        else:
            job_analyzer = st.session_state.get("job_analyzer")
            lineage_analyzer = st.session_state.get("lineage_for_job")

        if job_analyzer and job_analyzer.job_files:
            st.subheader("选择功能")
            func_choice = st.radio(
                "**功能**",
                [
                    "按任务名检测依赖 + 漏配分析",
                    "批量检测多个任务",
                    "按目录检测所有漏配依赖",
                    "添加/修改依赖配置",
                    "🚀 一键补全所有漏配依赖",
                ],
                label_visibility="collapsed"
            )

            if func_choice == "按任务名检测依赖 + 漏配分析":
                _run_single_job_check(job_analyzer, lineage_analyzer)
            elif func_choice == "批量检测多个任务":
                _run_batch_job_check(job_analyzer, lineage_analyzer)
            elif func_choice == "按目录检测所有漏配依赖":
                _run_missing_dep_check(job_analyzer, lineage_analyzer)
            elif func_choice == "添加/修改依赖配置":
                _run_add_dependency(job_analyzer)
            elif func_choice == "🚀 一键补全所有漏配依赖":
                _run_auto_fix_all(job_analyzer, lineage_analyzer)


def _run_single_job_check(analyzer: JobDependencyAnalyzer, lineage_analyzer=None):
    """【修复1】按任务名检测 - 增加漏配依赖输出"""
    job_history = load_job_history()

    col1, col2 = st.columns([2, 1])
    with col1:
        task_input = st.text_input("输入要检测的任务名", value="", help=".job 文件名，不含后缀")
    with col2:
        st.write("**最近搜索:**")
        if job_history:
            st.caption(", ".join(job_history[-5:]))

    if not st.button("开始检测", type="primary"):
        return

    if not task_input.strip():
        st.warning("请输入任务名")
        return

    save_job_history(job_history + [task_input.strip()])

    result = analyzer.check_task_dependency(task_input.strip())
    if not result:
        st.error(f"未找到任务: {task_input}")
        return

    # 安全获取属性，避免缓存的旧版本没有新属性
    direct_deps = getattr(result, 'direct_deps', []) or []
    cross_deps = getattr(result, 'cross_deps', []) or []
    has_direct_dep = getattr(result, 'has_direct_dep', False)
    has_cross_dep = getattr(result, 'has_cross_dep', False)

    st.success(f"找到任务: `{result.job_name}`")
    st.caption(f"文件路径: `{result.job_path}`")

    # 基本信息
    c1, c2 = st.columns(2)
    with c1:
        st.metric("直接依赖 (dependencies)", f"{len(direct_deps)} 个" if has_direct_dep else "无")
    with c2:
        st.metric("跨流依赖 (cross_dependencies)", f"{len(cross_deps)} 个" if has_cross_dep else "无")

    if direct_deps:
        st.markdown("**已配置的直接依赖:**")
        for dep in direct_deps:
            mark = "✅" if dep in analyzer.all_job_names else "❌ 未找到对应 .job"
            st.write(f"- {dep} {mark}")
    if cross_deps:
        st.markdown("**已配置的跨流依赖:**")
        for dep in cross_deps:
            st.write(f"- `{dep}`")

    # 【核心】漏配依赖检测（需要 SQL 血缘分析）
    if lineage_analyzer:
        st.divider()
        st.markdown("**🔍 SQL 血缘分析 — 漏配依赖检测**")
        enriched = analyzer.check_missing_deps_from_sql(lineage_analyzer, result.job_name)

        # 协调节点跳过
        if enriched and getattr(enriched, 'skipped', False):
            st.info(f"⏭️ {getattr(enriched, 'skipped_reason', '已跳过')}")
            suggestions = getattr(result, 'suggestions', []) or []
            if suggestions:
                st.warning("**其他建议:**")
                for s in suggestions:
                    st.write(f"- {s}")
            return

        # 安全获取属性
        expected_deps = getattr(enriched, 'expected_deps', []) if enriched else []
        missing_deps = getattr(enriched, 'missing_deps', []) if enriched else []
        missing_cross_deps = getattr(enriched, 'missing_cross_deps', []) if enriched else []
        configured_cross_jobs = getattr(enriched, 'configured_cross_jobs', []) if enriched else []
        external_deps = getattr(enriched, 'external_deps', []) if enriched else []
        inferred_deps = getattr(enriched, 'inferred_deps', []) if enriched else []
        multi_warnings = getattr(enriched, 'multi_producer_warnings', []) if enriched else []

        if enriched and (expected_deps or external_deps):
            cols = st.columns(5)
            with cols[0]:
                st.metric("SQL 应有依赖", f"{len(expected_deps)} 个")
            with cols[1]:
                if missing_deps:
                    st.metric("⚠️ 漏配", f"{len(missing_deps)} 个")
                else:
                    st.metric("✅ 漏配", "0")
            with cols[2]:
                st.metric("🔄 跨流已配", f"{len(configured_cross_jobs)} 个")
            with cols[3]:
                st.metric("🔗 外部依赖", f"{len(external_deps)} 个")
            with cols[4]:
                st.metric("📐 规则推导", f"{len(inferred_deps)} 个")

            if expected_deps:
                with st.expander("SQL 分析出的应有依赖列表", expanded=False):
                    # 构建已配置集合（含 direct_deps 和 cross_deps 中引用的 job）
                    all_configured = set(direct_deps) | set(configured_cross_jobs)
                    for d in expected_deps:
                        if d in all_configured:
                            source = ""
                            if d in configured_cross_jobs:
                                source = " (cross_dependencies)"
                            elif d in direct_deps:
                                source = " (dependencies)"
                            st.write(f"- {d} ✅ 已配置{source}")
                        else:
                            st.write(f"- {d} ❌ 漏配")

            if missing_cross_deps:
                with st.expander("🔄 漏配跨流依赖（将写入 cross_dependencies）", expanded=True):
                    st.caption("以下依赖将按 `${project.code}.${flow.name}.job_name` 格式写入 cross_dependencies：")
                    for d in missing_cross_deps:
                        st.code(d)

            if external_deps:
                with st.expander("🔗 外部依赖（ODS层/外部数据源，无需配置）", expanded=False):
                    st.caption("以下源表来自外部系统，本项目无对应 INSERT 任务，不需要在 dependencies 中配置。")
                    for d in external_deps:
                        st.write(f"- {d}")

            if inferred_deps:
                with st.expander("📐 命名规则推导的依赖", expanded=False):
                    st.caption("以下依赖由命名规则 job_insert_{db}_{table} 推导，非实际 SQL 扫描得出。")
                    for d in inferred_deps:
                        st.write(f"- {d}")

            if multi_warnings:
                with st.expander("⚠️ 冲突警告", expanded=False):
                    for w in multi_warnings:
                        st.warning(w)

            if missing_cross_deps:
                st.error(f"⚠️ 发现 **{len(missing_deps)} 个漏配依赖**（{len(missing_cross_deps)} 个将写入 cross_dependencies）")
                if st.button("一键补全这些漏配依赖（写入 cross_dependencies）", key="single_fix", type="primary"):
                    ok, msg = analyzer.add_dependency(result.job_name, cross_dependencies=missing_cross_deps, mode="append")
                    if ok:
                        st.success(msg)
                        st.session_state["job_analyzer"] = analyzer
                    else:
                        st.error(msg)
            elif expected_deps:
                st.success("✓ 所有 SQL 分析出的上游依赖均已正确配置！")
        elif enriched and not getattr(enriched, 'external_deps', None):
            st.info("该任务在 SQL 血缘中未发现可关联的上游表，或该任务为数据源入口任务。")
    else:
        st.info("提示：需先确保 SQL 文件已扫描完成才能进行漏配分析。")

    suggestions = getattr(result, 'suggestions', []) or []
    if suggestions:
        st.warning("**其他建议:**")
        for s in suggestions:
            st.write(f"- {s}")


def _run_batch_job_check(analyzer: JobDependencyAnalyzer, lineage_analyzer=None):
    """【修复2】批量检测 - 输出具体任务名和漏配依赖"""
    inputs = st.text_area(
        "输入任务名（逗号/换行分隔）",
        value="",
        height=120,
        help="批量输入 .job 任务名"
    )
    if not st.button("批量检测", type="primary"):
        return

    if not inputs.strip():
        st.warning("请输入至少一个任务名")
        return

    names = [n.strip() for n in inputs.replace('\n', ',').split(',') if n.strip()]
    results = []
    not_found = []

    progress = st.progress(0, text="正在检测...")
    for i, name in enumerate(names):
        r = analyzer.check_task_dependency(name)
        if r:
            # 如果有血缘分析器，补充漏配信息
            if lineage_analyzer:
                r = analyzer.check_missing_deps_from_sql(lineage_analyzer, r.job_name)
            results.append(r)
        else:
            not_found.append(name)
        progress.progress((i + 1) / len(names), text=f"已检测 {i+1}/{len(names)}")

    # 结果汇总
    st.subheader("检测结果汇总")
    has_missing_count = sum(1 for r in results if getattr(r, 'missing_deps', None))
    has_cross_configured = sum(1 for r in results if getattr(r, 'configured_cross_jobs', None))
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("总检测数", len(results))
    m2.metric("有直接依赖", sum(1 for r in results if getattr(r, 'has_direct_dep', False)))
    m3.metric("跨流已配", has_cross_configured)
    m4.metric("无任何依赖", sum(1 for r in results if not getattr(r, 'has_direct_dep', False) and not getattr(r, 'has_cross_dep', False)))
    m5.metric("⚠️ 有漏配依赖", has_missing_count)

    # 详细输出每个任务
    for r in results:
        r_missing = getattr(r, 'missing_deps', None) or []
        r_missing_cross = getattr(r, 'missing_cross_deps', None) or []
        r_conf_cross = getattr(r, 'configured_cross_jobs', None) or []
        missing_info = f" (漏配 {len(r_missing)})" if r_missing else ""
        with st.expander(f"{'⚠️ ' if r_missing else '✅ '}{r.job_name}{missing_info}", 
                          expanded=len(results) <= 3 and bool(r_missing)):
            r_direct = getattr(r, 'direct_deps', []) or []
            r_cross = getattr(r, 'cross_deps', []) or []
            cols = st.columns(3)
            with cols[0]:
                st.write(f"**直接依赖:** {len(r_direct)} 个")
                for d in r_direct:
                    st.write(f"  - {d}")
            with cols[1]:
                st.write(f"**跨流已配:** {len(r_conf_cross)} 个")
                for d in r_cross:
                    st.write(f"  - `{d}`")
            with cols[2]:
                st.write(f"**漏配依赖:** {len(r_missing)} 个")
                if r_missing_cross:
                    for d in r_missing_cross[:10]:
                        st.error(f"  ❌ `{d}`")
                    if len(r_missing_cross) > 10:
                        st.error(f"  ... 及其他 {len(r_missing_cross) - 10} 个")
                elif r_missing:
                    for d in r_missing[:10]:
                        st.error(f"  ❌ {d}")
                    if len(r_missing) > 10:
                        st.error(f"  ... 及其他 {len(r_missing) - 10} 个")
                else:
                    st.write("  ✓ 无漏配")

    if not_found:
        st.error(f"未找到: {', '.join(not_found[:10])}")


def _run_missing_dep_check(analyzer: JobDependencyAnalyzer, lineage_analyzer=None):
    """【修复3】按目录检测漏配依赖 - 用纯文本替代 st.dataframe 避免 pyarrow 报错"""
    st.info("扫描所有 .job 任务，基于 SQL 血缘分析找出漏配依赖")

    if not st.button("开始全面检测", type="primary"):
        return

    if not lineage_analyzer:
        st.error("需要先扫描 SQL 文件才能进行漏配检测。请重新点击「扫描」按钮。")
        return

    with st.spinner("正在分析所有任务的漏配依赖（可能需要较长时间）..."):
        results = analyzer.batch_check_missing_deps_from_sql(lineage_analyzer, limit=2000)

    # 统计
    total_jobs = len(analyzer.job_files)
    has_missing = len(results)
    ok_count = total_jobs - has_missing

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("总任务数", total_jobs)
    c2.metric("✅ 配置正确", ok_count)
    c3.metric("⚠️ 有漏配", has_missing)
    c4.metric("漏配率", f"{has_missing/total_jobs*100:.1f}%" if total_jobs else "0%")

    if results:
        st.subheader(f"漏配依赖任务详情 ({has_missing} 个)")

        # 用表格文本替代 st.dataframe（避免 pyarrow 问题）
        header = "| # | 任务名 | 已配置依赖 | 跨流已配 | 漏配依赖 | 文件路径 |"
        separator = "|---|--------|-----------|---------|---------|----------|"
        table_lines = [header, separator]
        for i, r in enumerate(results[:100], 1):  # 限制显示前 100 条
            path_short = r.job_path.replace("\\", "/").split("/")[-3:]
            path_str = "/".join(path_short)
            r_direct = getattr(r, 'direct_deps', []) or []
            r_conf_cross = getattr(r, 'configured_cross_jobs', []) or []
            r_missing = getattr(r, 'missing_deps', []) or []
            r_missing_cross = getattr(r, 'missing_cross_deps', []) or []
            existing = ', '.join(r_direct[:3]) + ('...' if len(r_direct) > 3 else '')
            conf_cross_str = ', '.join(r_conf_cross[:3]) + ('...' if len(r_conf_cross) > 3 else '')
            # 优先显示 cross_dependencies 格式的漏配
            missing_display = r_missing_cross if r_missing_cross else r_missing
            missing = ', '.join(missing_display[:5]) + ('...' if len(missing_display) > 5 else '')
            table_lines.append(f"| {i} | `{r.job_name}` | {existing or '-'} | {conf_cross_str or '-'} | **{missing}** | {path_str} |")

        st.markdown('\n'.join(table_lines))

        if has_missing > 100:
            st.info(f"仅展示前 100 条，共 {has_missing} 条记录。请使用「一键补全」功能处理。")

        # 导出 CSV
        import csv, io
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=["序号", "任务名", "已配置依赖数", "跨流已配数", "漏配依赖数", "漏配详情", "文件路径"])
        writer.writeheader()
        for i, r in enumerate(results, 1):
            r_direct = getattr(r, 'direct_deps', []) or []
            r_conf_cross = getattr(r, 'configured_cross_jobs', []) or []
            r_missing = getattr(r, 'missing_deps', []) or []
            r_missing_cross = getattr(r, 'missing_cross_deps', []) or []
            # 导出 cross_dependencies 格式的漏配
            missing_export = r_missing_cross if r_missing_cross else r_missing
            writer.writerow({
                "序号": i,
                "任务名": r.job_name,
                "已配置依赖数": len(r_direct),
                "跨流已配数": len(r_conf_cross),
                "漏配依赖数": len(r_missing),
                "漏配详情": ';'.join(missing_export),
                "文件路径": r.job_path,
            })
        st.download_button("📥 下载漏配报告 CSV", buf.getvalue(),
                         file_name="missing_dependencies_report.csv", mime="text/csv")
    else:
        st.success("🎉 所有任务的依赖配置均正确，没有发现漏配！")


def _run_add_dependency(analyzer: JobDependencyAnalyzer):
    """【修复4】添加/修改依赖 - 增加写入验证"""
    job_history = load_job_history()

    c1, c2 = st.columns([2, 1])
    with c1:
        task_input = st.text_input("输入任务名", value="", help=".job 文件名不含后缀")
    with c2:
        st.write("**最近搜索:**")
        if job_history:
            st.caption(", ".join(job_history[-5:]))

    if not task_input.strip():
        st.info("请输入要修改的任务名")
        return

    result = analyzer.check_task_dependency(task_input.strip())
    if not result:
        st.error(f"未找到任务: {task_input}")
        return

    st.success(f"找到: `{result.job_name}`")
    r_direct = getattr(result, 'direct_deps', []) or []
    r_cross = getattr(result, 'cross_deps', []) or []
    st.markdown(f"**当前配置:**")
    st.write(f"- 直接依赖: {r_direct if r_direct else '无'}")
    st.write(f"- 跨流依赖: {r_cross if r_cross else '无'}")
    st.caption(f"文件: `{result.job_path}`")

    st.subheader("添加依赖")
    mode = st.radio("模式", ["追加", "替换"], horizontal=True)

    cd1, cd2 = st.columns(2)
    with cd1:
        new_deps = st.text_area("直接依赖 (dependencies)", value="", height=80,
                                help="逗号分隔的任务名")
    with cd2:
        new_cross = st.text_area("跨流依赖 (cross_dependencies)", value="", height=80,
                                 help="${project}.${flow}.job 格式")

    if not st.button("💾 保存到文件", type="primary"):
        return

    deps = [d.strip() for d in new_deps.split(',') if d.strip()] if new_deps.strip() else None
    cross = [d.strip() for d in new_cross.split(',') if d.strip()] if new_cross.strip() else None

    if not deps and not cross:
        st.warning("请至少填写一项")
        return

    mode_str = "replace" if mode == "替换" else "append"

    # 显示即将执行的写操作预览
    with st.expander("📋 写入前预览", expanded=True):
        if deps:
            st.code(f"dependencies={'追加' if mode_str=='append' else '替换'} → {deps}", language='text')
        if cross:
            st.code(f"cross_dependencies={'追加' if mode_str=='append' else '替换'} → {cross}", language='text')

    success, msg = analyzer.add_dependency(task_input.strip(), dependencies=deps,
                                          cross_dependencies=cross, mode=mode_str)
    if success:
        st.success(f"✅ {msg}")

        # 验证：重新读取文件确认写入成功
        verify_result = analyzer.check_task_dependency(task_input.strip())
        if verify_result:
            v_direct = getattr(verify_result, 'direct_deps', []) or []
            v_cross = getattr(verify_result, 'cross_deps', []) or []
            st.caption("验证 - 写入后当前配置:")
            st.json({
                "direct_deps": v_direct,
                "cross_deps": v_cross
            })

        st.session_state["job_analyzer"] = analyzer
    else:
        st.error(f"❌ {msg}")


def _run_auto_fix_all(analyzer: JobDependencyAnalyzer, lineage_analyzer):
    """【新增5】一键补全所有漏配依赖"""
    st.warning("⚠️ 此操作将自动向所有漏配任务的 .job 文件写入依赖配置！建议先备份。")

    if not lineage_analyzer:
        st.error("需要先完成扫描才能执行一键补全")
        return

    col_dry, col_exec = st.columns(2)
    with col_dry:
        dry_run = st.button("👁️ 预览模式（不写入）", type="secondary", use_container_width=True)
    with col_exec:
        do_fix = st.button("🚀 执行一键补全（真实写入）", type="primary", use_container_width=True)

    if not dry_run and not do_fix:
        return

    is_dry = dry_run and not do_fix
    mode_label = "👁️ 预览" if is_dry else "🚀 真实写入"

    with st.spinner(f"{mode_label} 中，正在分析所有任务..."):
        stats = analyzer.auto_fix_all_missing(lineage_analyzer, dry_run=is_dry)

    # 结果汇总
    st.subheader(f"{mode_label} 结果汇总")
    g1, g2, g3, g4, g5 = st.columns(5)
    g1.metric("已检查", stats["total_checked"])
    g2.metric("✅ 将补全" if is_dry else "✅ 已补全", stats["fixed"])
    g3.metric("跳过-无需操作", stats["skipped_already_ok"])
    g4.metric("跳过-无法确定格式", stats.get("skipped_no_format", stats.get("skipped_no_sql", 0)))
    if stats["errors"]:
        g5.metric("❌ 错误", len(stats["errors"]))
        for err in stats["errors"]:
            st.error(err)
    else:
        g5.metric("错误", "0")

    # 详细列表
    if stats["details"]:
        st.subheader(f"补全明细 ({len(stats['details'])} 个任务)")
        detail_header = "| # | 任务名 | 新增 cross_dependencies |"
        detail_sep = "|---|--------|----------|"
        detail_lines = [detail_header, detail_sep]
        for i, (jname, added_deps) in enumerate(stats["details"][:50], 1):
            # 截断长格式字符串以便显示
            dep_display = []
            for d in added_deps[:3]:
                if len(d) > 60:
                    dep_display.append(f"{d[:57]}...")
                else:
                    dep_display.append(d)
            dep_str = ', '.join(dep_display)
            if len(added_deps) > 3:
                dep_str += f"... (+{len(added_deps)-3})"
            detail_lines.append(f"| {i} | `{jname}` | {dep_str} |")

        st.markdown('\n'.join(detail_lines))
        if len(stats["details"]) > 50:
            st.info(f"仅展示前 50 条，共 {len(stats['details'])} 条")

        # 导出
        import csv, io
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["序号", "任务名", "新增依赖数量", "新增依赖列表"])
        for i, (jname, added_deps) in enumerate(stats["details"], 1):
            w.writerow([i, jname, len(added_deps), ';'.join(added_deps)])
        st.download_button("📥 下载补全报告 CSV", buf.getvalue(),
                         file_name="auto_fix_report.csv", mime="text/csv")

    if not is_dry and stats["fixed"] > 0:
        st.balloons()
        st.success(f"🎉 一键补全完成！共处理 {stats['fixed']} 个任务的漏配依赖。")


def main():
    st.set_page_config(page_title="项目分析", layout="wide")

    st.title("项目分析")
    st.write("支持表/任务血缘分析、Job 依赖检测与漏配补全（基于 SQL+Job 联合分析）")

    # 选择功能 Tab
    tab1, tab2 = st.tabs(["📊 表/任务血缘分析", "🔗 Job 依赖检测"])

    # ── Tab2: Job 依赖检测（新功能）──
    with tab2:
        run_job_dependency_analysis()

    # ── Tab1: 表/任务血缘分析（原有功能）──
    with tab1:
        _run_lineage_analysis()


def _run_lineage_analysis():
    """原有血缘分析功能的完整逻辑"""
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
    sql_only = st.sidebar.checkbox("只扫描 .sql（最快）", value=True, help="勾选后仅扫描/解析 .sql 文件，跳过 .hql/.json/.job/.sh。")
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
                last_sql = [t for t in task_history if str(t).lower().endswith(".sql")]
                st.sidebar.write(", ".join([os.path.basename(t) for t in last_sql[-10:]]))
            else:
                st.sidebar.write("暂无历史记录。")

            sql_task_options = sorted(
                {
                    t
                    for t in set(task_history).union(getattr(analyzer, "all_tasks", set()))
                    if str(t).lower().endswith(".sql")
                }
            )
            selected_tasks = st.multiselect(
                "从历史/已发现的任务中选择（可多选）",
                options=sql_task_options,
                default=[],
                help="支持多选；也可以在左侧手工输入任务名（可逗号分隔多个）。",
                format_func=lambda x: os.path.basename(str(x)),
            )
            if selected_tasks:
                st.caption("已选任务全路径：")
                for t in selected_tasks:
                    st.caption(f"- `{t}`")

    mode = st.radio(
        "上游分析模式",
        ["仅当前任务", "递归所有上游任务"],
        index=0,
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

                # 递归模式下，增加“全部上游表（递归汇总）”，与按任务名风格一致
                all_up_tables: List[str] = []
                if mode == "递归所有上游任务" and upstream:
                    # upstream 里 key 就是所有递归上游表；再加上直接上游，去重
                    up_set: Set[str] = set(upstream.keys())
                    up_set.update(direct_sources)
                    all_up_tables = sorted(up_set)
                    st.markdown("**全部上游表（递归汇总）：**")
                    st.text("\n".join(all_up_tables))

                # 递归模式下，补充“上游任务树（递归）”，格式与按任务名一致
                merged_up_tasks: Dict[str, dict] = {}
                merged_by_level: Dict[int, List[str]] = {}
                if mode == "递归所有上游任务" and tasks:
                    for t in tasks:
                        up_tasks = analyzer.get_task_upstream_tasks(t)
                        for up_name, info in (up_tasks or {}).items():
                            lvl = int(info.get("level", 1))
                            existing = merged_up_tasks.get(up_name)
                            if existing is None:
                                merged_up_tasks[up_name] = {
                                    "level": lvl,
                                    "targets": sorted(set(info.get("targets", []) or [])),
                                    "sources": sorted(set(info.get("sources", []) or [])),
                                }
                            else:
                                existing["level"] = min(int(existing.get("level", lvl)), lvl)
                                existing["targets"] = sorted(set(existing.get("targets", [])) | set(info.get("targets", []) or []))
                                existing["sources"] = sorted(set(existing.get("sources", [])) | set(info.get("sources", []) or []))

                    if merged_up_tasks:
                        st.markdown("**上游任务树（递归）：**")
                        for up_name, info in merged_up_tasks.items():
                            merged_by_level.setdefault(int(info.get("level", 1)), []).append(up_name)

                        for level in sorted(merged_by_level.keys()):
                            st.markdown(f"- 第 {level} 层：")
                            for tname in sorted(merged_by_level[level]):
                                info = merged_up_tasks.get(tname, {})
                                t_targets = info.get("targets", [])
                                t_sources = info.get("sources", [])
                                st.write(f"  - `{tname}`")
                                st.write(f"    - 产出表：{', '.join(t_targets) if t_targets else '无'}")
                                st.write(f"    - 依赖表：{', '.join(t_sources) if t_sources else '无'}")
                    else:
                        st.markdown("**上游任务树（递归）：**")
                        st.write("未找到上游任务。")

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

                # 导出按钮 - 表分析结果
                export_lines: List[str] = []
                export_lines.append(f"表: {table}")
                export_lines.append("")
                export_lines.append("对应任务文件：")
                export_lines.extend(tasks or ["(无对应任务)"])
                export_lines.append("")
                export_lines.append("直接上游表（当前任务的一层来源）：")
                export_lines.extend(direct_sources or ["(未发现直接上游表)"])
                if all_up_tables:
                    export_lines.append("")
                    export_lines.append("全部上游表（递归汇总）：")
                    export_lines.extend(all_up_tables)
                if merged_up_tasks:
                    export_lines.append("")
                    export_lines.append("上游任务树（递归）：")
                    for level in sorted(merged_by_level.keys()):
                        export_lines.append(f"第 {level} 层：")
                        for tname in sorted(merged_by_level[level]):
                            info = merged_up_tasks.get(tname, {})
                            t_targets = info.get("targets", [])
                            t_sources = info.get("sources", [])
                            export_lines.append(f"  - {tname}")
                            export_lines.append(f"    - 产出表：{', '.join(t_targets) if t_targets else '无'}")
                            export_lines.append(f"    - 依赖表：{', '.join(t_sources) if t_sources else '无'}")
                export_lines.append("")
                export_lines.append("上游血缘树：")
                if upstream:
                    for level in sorted(by_level.keys()):
                        export_lines.append(f"第 {level} 层：")
                        for tbl in sorted(by_level[level]):
                            t_tasks = analyzer.table_tasks.get(tbl, [])
                            task_str = ", ".join(t_tasks) if t_tasks else "无对应任务"
                            export_lines.append(f"  - {tbl}  （任务：{task_str}）")
                else:
                    export_lines.append("(未找到上游血缘)")

                export_text = "\n".join(export_lines)
                st.download_button(
                    label="导出该表结果为 TXT",
                    data=export_text,
                    file_name=f"table_lineage_{table.replace('.', '_')}.txt",
                    mime="text/plain",
                )

        return

    # --------- 按任务名 ---------
    manual_task_raw = manual_task or ""
    manual_task_list = [t.strip() for t in manual_task_raw.split(",") if t.strip()]
    selected_task_list = list(selected_tasks) if "selected_tasks" in locals() else []
    user_task_inputs = manual_task_list + selected_task_list

    if not user_task_inputs:
        st.warning("请至少输入或选择一个任务名（支持多个，逗号分隔或多选）。")
        return

    all_history_updates: List[str] = []

    st.subheader("分析结果")

    for user_task_input in user_task_inputs:
        # 支持短任务名：先解析别名/模糊匹配，仅保留 .sql
        resolved = analyzer.resolve_task_names(user_task_input)
        resolved = [t for t in resolved if str(t).lower().endswith(".sql")]
        if not resolved:
            st.warning(f"未找到任务名：{user_task_input}（可能不在扫描范围内，或不是 .sql 文件）。")
            continue

        task_name = resolved[0]
        all_history_updates.append(task_name)

        recursive = mode == "递归所有上游任务"
        task_result = analyzer.analyze_task_lineage(task_name, recursive_upstream_tasks=recursive)

        with st.expander(f"任务：{task_name}", expanded=True):
            # 当前任务上下游表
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

            # 递归模式下追加“全部上游表”汇总
            upstream_tasks = task_result.get("upstream_tasks", {}) or {}
            if recursive and upstream_tasks:
                all_up_tables: Set[str] = set(cur_sources)
                for info in upstream_tasks.values():
                    all_up_tables.update(info.get("sources", []))
                st.markdown("**全部上游表（递归汇总）：**")
                if all_up_tables:
                    st.text("\n".join(sorted(all_up_tables)))
                else:
                    st.write("未汇总到上游表。")

            # 上游任务树保持原有格式
            if recursive:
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

            # 导出按钮 - 任务分析结果
            export_lines: List[str] = []
            export_lines.append(f"任务: {task_name}")
            export_lines.append("")
            export_lines.append("当前任务产出表（下游表）：")
            export_lines.extend(cur_targets or ["(未识别到产出表)"])
            export_lines.append("")
            export_lines.append("当前任务依赖表（上游表）：")
            export_lines.extend(cur_sources or ["(未识别到依赖表)"])
            if recursive and upstream_tasks:
                export_lines.append("")
                export_lines.append("全部上游表（递归汇总）：")
                export_lines.extend(sorted(all_up_tables))
                export_lines.append("")
                export_lines.append("上游任务树（递归）：")
                for level in sorted(by_level.keys()):
                    export_lines.append(f"第 {level} 层：")
                    for tname in sorted(by_level[level]):
                        info = upstream_tasks.get(tname, {})
                        t_targets = info.get("targets", [])
                        t_sources = info.get("sources", [])
                        export_lines.append(f"  - {tname}")
                        export_lines.append(f"    - 产出表：{', '.join(t_targets) if t_targets else '无'}")
                        export_lines.append(f"    - 依赖表：{', '.join(t_sources) if t_sources else '无'}")

            export_text = "\n".join(export_lines)
            st.download_button(
                label="导出该任务结果为 TXT",
                data=export_text,
                file_name=f"task_lineage_{os.path.basename(task_name).replace('.', '_')}.txt",
                mime="text/plain",
            )

    if all_history_updates:
        save_task_history(load_task_history() + all_history_updates)


if __name__ == "__main__":
    main()

