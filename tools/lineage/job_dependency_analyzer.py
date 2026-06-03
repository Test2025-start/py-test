#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Azkaban .job 文件依赖分析器
专门用于检测 .job 文件中的 dependencies 和 cross_dependencies 配置

核心功能：
1. 解析 .job 文件中的依赖配置
2. 结合 SQL 血缘分析，检测"应该配置但未配置"的依赖（漏配）
3. 支持添加/修改依赖配置（真实写入文件）
4. 一键批量补全所有漏配依赖
"""

import os
import re
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class JobDependency:
    """任务依赖信息"""
    job_name: str           # 任务名（不含 .job 后缀）
    job_path: str           # .job 文件完整路径
    dependencies: List[str] = field(default_factory=list)   # 直接依赖列表
    cross_dependencies: List[str] = field(default_factory=list)  # 跨流依赖列表
    has_dependencies: bool = False
    has_cross_dependencies: bool = False
    job_type: str = ""      # command / noop / flow 等
    is_coordinator: bool = False  # 是否为协调节点（不参与自动检测）


@dataclass
class DependencyCheckResult:
    """依赖检测结果 - 增强版，包含漏配依赖信息"""
    job_name: str
    job_path: str
    has_direct_dep: bool
    has_cross_dep: bool
    direct_deps: List[str]
    cross_deps: List[str]
    suggestions: List[str] = field(default_factory=list)
    # SQL 分析出的应有依赖（基于上游表 → 产出表任务）
    expected_deps: List[str] = field(default_factory=list)
    # 漏配的依赖（SQL分析出应该有但 .job 中没有的）— 纯 job 名
    missing_deps: List[str] = field(default_factory=list)
    # 漏配的跨流依赖格式化字符串（可直接写入 cross_dependencies）
    missing_cross_deps: List[str] = field(default_factory=list)
    # 已存在于现有 cross_dependencies 中的（已配）
    configured_cross_jobs: List[str] = field(default_factory=list)
    # 外部依赖（ODS层等，不需要配置）
    external_deps: List[str] = field(default_factory=list)
    # 命名规则推导出的依赖（table_tasks 中找不到时，按 job_insert_{db}_{table} 推导）
    inferred_deps: List[str] = field(default_factory=list)
    # 同一表被多个任务产出的警告
    multi_producer_warnings: List[str] = field(default_factory=list)
    # 跳过检测的原因（协调节点等）
    skipped: bool = False
    skipped_reason: str = ""


class JobDependencyAnalyzer:
    """.job 文件依赖分析器"""

    def __init__(self, project_path: str = "."):
        self.project_path = os.path.abspath(project_path)
        self.job_files: Dict[str, JobDependency] = {}  # job_name -> JobDependency
        self.all_job_names: Set[str] = set()

    @staticmethod
    def _parse_multi_line_value(content: str, key: str) -> List[str]:
        r"""
        解析 .job 文件中的 key=value，支持多行 \ 或 \\ 续写。

        例:
            cross_dependencies=${a}.${b}.job_x\
                           ,${c}.${d}.job_y\
                           ,job_z

        返回: ['${a}.${b}.job_x', '${c}.${d}.job_y', 'job_z']
        """
        target_prefix = key + '='
        all_lines = content.splitlines(True)  # keep line endings

        # 找到 key= 起始行
        start_idx = None
        for idx, raw_line in enumerate(all_lines):
            if raw_line.strip().startswith(target_prefix):
                start_idx = idx
                break

        if start_idx is None:
            return []

        # 收集所有续写行（当前行 + 以 \ 结尾的后续行）
        collected_raw = []
        for j in range(start_idx, len(all_lines)):
            collected_raw.append(all_lines[j])
            line_stripped = all_lines[j].rstrip()
            # 检查是否为续行：末尾有 \ 或 \\
            has_continuation = False
            tmp = line_stripped
            while tmp.endswith('\\'):
                tmp = tmp[:-1]
                has_continuation = True
            if not has_continuation:
                break

        # 将收集的原始行合并，去掉 key= 前缀
        merged = ''.join(collected_raw)
        eq_pos = merged.find('=')
        if eq_pos < 0:
            return []
        value_part = merged[eq_pos + 1:]

        # 清理：去掉所有 \ 和 \\ 续行标记、换行符、多余空白
        clean = value_part
        clean = clean.replace('\\', '')      # 去掉所有反斜杠（包括 \\ 变成空）
        clean = clean.replace('\r', '')
        clean = clean.replace('\n', ' ')
        clean = ' '.join(clean.split())     # 合并多余空白

        if not clean.strip():
            return []

        # 按 , 分割并清理每个元素
        items = [item.strip() for item in clean.split(',') if item.strip()]
        return items

    def _parse_job_file(self, file_path: str) -> Optional[JobDependency]:
        """解析单个 .job 文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='gbk') as f:
                    content = f.read()
            except Exception:
                return None
        except Exception:
            return None

        file_name = os.path.basename(file_path)
        job_name = file_name[:-4] if file_name.endswith('.job') else file_name

        # 解析 type（command / noop / flow 等）
        job_type = ""
        type_match = re.search(r'^type=(.+)$', content, re.MULTILINE)
        if type_match:
            job_type = type_match.group(1).strip()

        # 解析 dependencies（支持多行 \ 续写）
        dependencies = self._parse_multi_line_value(content, 'dependencies')

        # 解析 cross_dependencies（支持多行 \ 续写）
        cross_dependencies = self._parse_multi_line_value(content, 'cross_dependencies')

        # 判断是否为协调节点（纯编排不参与 SQL 检测）
        is_coordinator = (
            'all_sync' in job_name.lower()
            or 'coordinator' in job_name.lower()
            or 'orchestrator' in job_name.lower()
            or job_name.lower().startswith('start_')
            or job_name.lower().startswith('end_')
            or job_name.lower() == 'all_sync'
        )

        return JobDependency(
            job_name=job_name,
            job_path=file_path,
            dependencies=dependencies,
            cross_dependencies=cross_dependencies,
            has_dependencies=len(dependencies) > 0,
            has_cross_dependencies=len(cross_dependencies) > 0,
            job_type=job_type,
            is_coordinator=is_coordinator,
        )

    def scan_project(self, job_dir: Optional[str] = None) -> int:
        """扫描项目中的所有 .job 文件"""
        self.job_files.clear()
        self.all_job_names.clear()

        scan_path = os.path.abspath(job_dir) if job_dir else self.project_path

        for root, dirs, files in os.walk(scan_path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in
                      ('node_modules', '__pycache__', 'venv', '.venv', 'dist', 'build')]

            for file in files:
                if file.endswith('.job'):
                    file_path = os.path.join(root, file)
                    job_info = self._parse_job_file(file_path)
                    if job_info:
                        self.job_files[job_info.job_name] = job_info
                        self.all_job_names.add(job_info.job_name)

        return len(self.job_files)

    def check_task_dependency(self, task_name: str) -> Optional[DependencyCheckResult]:
        """按任务名检测依赖配置"""
        if task_name in self.job_files:
            job = self.job_files[task_name]
            return self._build_check_result(job)

        matches = [name for name in self.job_files.keys() if task_name in name]
        if len(matches) == 1:
            job = self.job_files[matches[0]]
            return self._build_check_result(job)
        elif len(matches) > 1:
            job = self.job_files[matches[0]]
            result = self._build_check_result(job)
            result.suggestions.append(f"找到多个匹配的任务: {', '.join(matches[:5])}")
            if len(matches) > 5:
                result.suggestions.append(f"...共 {len(matches)} 个")
            return result

        return None

    def _build_check_result(self, job: JobDependency) -> DependencyCheckResult:
        """构建检测结果"""
        suggestions = []

        if not job.has_dependencies and not job.has_cross_dependencies:
            suggestions.append("该任务没有任何依赖配置，可能需要添加 dependencies")

        for dep in job.dependencies:
            if dep not in self.all_job_names:
                suggestions.append(f"直接依赖 '{dep}' 在当前项目中未找到对应 .job 文件")

        return DependencyCheckResult(
            job_name=job.job_name,
            job_path=job.job_path,
            has_direct_dep=job.has_dependencies,
            has_cross_dep=job.has_cross_dependencies,
            direct_deps=job.dependencies.copy(),
            cross_deps=job.cross_dependencies.copy(),
            suggestions=suggestions
        )

    # ── 表 → Job 反向索引（规则 Section 2）──
    # 缓存：避免每次检测都重建索引
    _table_job_index_cache: Dict[str, List[str]] = {}
    _index_built: bool = False

    def _table_to_job_name(self, table_name: str) -> str:
        """
        规则 Section 2：db.table → job_insert_{db}_{table}
        其中 db.table 中的 . 替换为 _，前缀 job_insert_

        例：dim_oc.dim_oc_pms_performance_employee_day
          → job_insert_dim_oc_dim_oc_pms_performance_employee_day
        """
        # db.table 中的点号替换为下划线
        normalized = table_name.replace('.', '_')
        return f"job_insert_{normalized}"

    def _is_ods_table(self, table_name: str) -> bool:
        """规则 Section 4：ODS 层源表由外部同步任务导入"""
        parts = table_name.split('.', 1)
        if len(parts) >= 2 and parts[0].lower().startswith('ods'):
            return True
        if len(parts) >= 1 and parts[0].lower().startswith('ods_'):
            return True
        return False

    def _build_table_job_index(self, lineage_analyzer) -> Dict[str, List[str]]:
        """
        构建完整的「表 → 产出该表的 Job」反向索引。

        策略（优先级从高到低）：
        1. 从 table_tasks 扫描结果中提取（精确，来自实际 SQL 扫描）
        2. 对 table_tasks 中找不到的，按命名规则 job_insert_{db}_{table} 推导
        3. 检测同一表是否被多个 SQL 产出（冲突警告）
        """
        if self._index_built:
            return self._table_job_index_cache

        table_tasks = getattr(lineage_analyzer, 'table_tasks', {})
        index: Dict[str, List[str]] = {}

        # 策略1：从实际 SQL 扫描结果中提取
        for table, producers in table_tasks.items():
            job_names = []
            for producer in producers:
                # 将完整路径转为短 job 名
                job_n = producer.replace(".sql", "").replace("\\", "/").split("/")[-1]
                if job_n:
                    job_names.append(job_n)
            if job_names:
                # 去重
                seen = set()
                unique_jobs = []
                for j in job_names:
                    if j not in seen:
                        seen.add(j)
                        unique_jobs.append(j)
                index[table] = unique_jobs

        # 策略2：对未被扫描到的表，按命名规则推导
        # 扫描所有上游表，找出那些没有对应 INSERT SQL 的表
        # 对 ODS 表不推导（规则：外部依赖）
        # 对非 ODS 表：推导 job_insert_{db}_{table}

        self._table_job_index_cache = index
        self._index_built = True
        return index

    def _resolve_table_producers(self, table_name: str, lineage_analyzer) -> Tuple[List[str], bool, List[str]]:
        """
        解析某个源表的上游产出任务。

        Returns:
            (producer_jobs, is_external, warnings)
            - producer_jobs: 产出该表的 job 名列表
            - is_external: 是否为外部依赖（ODS层，无需配置）
            - warnings: 警告信息（如表被多个任务产出）
        """
        index = self._build_table_job_index(lineage_analyzer)

        producers = index.get(table_name, [])
        warnings = []

        # 规则 Section 4：同一表被多个 SQL 产出 → 警告
        if len(producers) > 1:
            warnings.append(
                f"表 '{table_name}' 被 {len(producers)} 个任务产出，可能存在冲突: {', '.join(producers[:5])}"
            )

        # 如果 table_tasks 中找不到，尝试命名规则推导
        if not producers:
            # 规则 Section 4：ODS 层 → 外部依赖，不要求配置
            if self._is_ods_table(table_name):
                return [], True, warnings

            # 非 ODS 表：按命名规则推导
            inferred_job = self._table_to_job_name(table_name)
            # 检查推导出的 job 是否存在于项目中
            if inferred_job in self.all_job_names:
                producers = [inferred_job]
            else:
                # 推导出的 job 也不存在 → 可能是外部依赖
                return [], True, warnings

        return producers, False, warnings


    # ── 跨流依赖格式构建（规则 Section 5：依赖配置规则）──
    _cross_dep_format_cache: Dict[str, str] = {}  # upstream_job_name → cross_dep_format
    _cross_dep_reverse_built: bool = False

    def _extract_job_flow_name(self, job_path: str) -> str:
        """从 .job 文件路径提取 flow 名称"""
        # 路径结构: D:\Git\{project}\...\flow\job_xxx.job
        # flow 名通常是 flow 目录的上级子目录名
        normalized = job_path.replace("\\", "/")
        parts = normalized.split("/")
        # 找到 flow 目录位置，取它之前的目录名
        for i, p in enumerate(parts):
            if p == 'flow' and i > 0:
                return parts[i - 1]
        return ""

    def _extract_project_subdir(self, job_path: str) -> str:
        """从 .job 文件路径提取项目子目录（如 oc-dw, oc-analysis）"""
        # 路径: D:\Git\{repo}\{subdir}\target\...
        normalized = job_path.replace("\\", "/")
        parts = normalized.split("/")
        try:
            git_idx = parts.index('Git') if 'Git' in parts else parts.index('git')
            if git_idx + 2 < len(parts):
                return parts[git_idx + 2]  # repo_name/subdir 之后
        except ValueError:
            pass
        return ""

    def _build_cross_dep_reverse_index(self) -> None:
        """从所有现有 cross_dependencies 中学习映射: upstream_job → (project_code, flow_name)"""
        if self._cross_dep_reverse_built:
            return

        # 收集所有 existing cross_deps 中的 target_job → project_code → flow_name
        # key: upstream_job_name, value: list of (project_code, flow_name)
        raw: Dict[str, List[Tuple[str, str]]] = {}

        for job_name, job in self.job_files.items():
            for cd in job.cross_dependencies:
                if not cd.startswith('${'):
                    continue
                m = re.match(r'^\$\{([^}]+)\}\.\$\{([^}]+)\}\.(.+)$', cd)
                if not m:
                    continue
                proj_code = m.group(1)     # e.g. "dw.oc.project.code"
                flow_name = m.group(2)     # e.g. "dw.oc.project.flow.name"
                target_job = m.group(3)    # e.g. "job_insert_xxx"

                if target_job not in raw:
                    raw[target_job] = []
                raw[target_job].append((proj_code, flow_name))

        # 对每个 upstream job，选最常见的 (proj_code, flow_name)
        for target_job, pairs in raw.items():
            # 取最常见的组合
            from collections import Counter
            most_common = Counter(pairs).most_common(1)[0][0]
            proj_code, flow_name = most_common
            self._cross_dep_format_cache[target_job] = f"${{{proj_code}}}.${{{flow_name}}}.{target_job}"

        self._cross_dep_reverse_built = True

    def _get_cross_dep_format(self, upstream_job_name: str) -> Optional[str]:
        """
        获取上游 job 的 cross_dependency 格式化字符串。

        Returns:
            "${project.code}.${flow.name}.job_name" 或 None（无法确定时）
        """
        self._build_cross_dep_reverse_index()

        # 从现有 cross_deps 中查找
        if upstream_job_name in self._cross_dep_format_cache:
            return self._cross_dep_format_cache[upstream_job_name]

        # 如果找不到，尝试用目录结构推断
        if upstream_job_name in self.job_files:
            job = self.job_files[upstream_job_name]
            flow = self._extract_job_flow_name(job.job_path)
            subdir = self._extract_project_subdir(job.job_path)

            # 基于子目录模式推断 project code（从现有 cross_deps 中学习到的映射）
            DIR_CODE_MAP = {}
            for cached_job, fmt in self._cross_dep_format_cache.items():
                if cached_job in self.job_files:
                    cached_subdir = self._extract_project_subdir(
                        self.job_files[cached_job].job_path)
                    if cached_subdir:
                        # 从格式中提取 project_code 部分
                        m = re.match(r'^\$\{([^}]+)\}\.', fmt)
                        if m:
                            DIR_CODE_MAP[cached_subdir] = m.group(1)

            if subdir in DIR_CODE_MAP:
                proj_code = DIR_CODE_MAP[subdir]

                # 尝试推断 flow 名称参数
                # 通常格式: $pms.opt.project.code 所以 flow 是 $pms.opt.project.flow.name
                # 简化：用 project.code 的父级作为 flow 前缀
                flow_prefix = '.'.join(proj_code.split('.')[:-1]) if '.' in proj_code else proj_code
                flow_param = f"{flow_prefix}.project.flow.name"

                cross_fmt = f"${{{proj_code}}}.${{{flow_param}}}.{upstream_job_name}"
                self._cross_dep_format_cache[upstream_job_name] = cross_fmt
                return cross_fmt

        return None

    def _extract_jobs_from_cross_deps(self, cross_deps: List[str]) -> Set[str]:
        """从 cross_dependencies 列表中提取引用的 job 名"""
        jobs = set()
        for cd in cross_deps:
            # 格式1（标准）: ${xxx}.${yyy}.job_name  (三段式)
            m = re.match(r'^\$\{[^}]+\}\.\$\{[^}]+\}\.(.+)$', cd)
            if m:
                jobs.add(m.group(1))
                continue

            # 格式2（简化）: ${xxx}.job_name  (两段式，无 flow name)
            m2 = re.match(r'^\$\{[^}]+\}\.(.+)$', cd)
            if m2:
                jobs.add(m2.group(1))
                continue

            # 非变量格式（如 jn:xxx）
            jobs.add(cd)
        return jobs


    # ── SQL 血缘漏配检测（规则 Section 3）──

    def _find_sql_task_sources(self, lineage_analyzer, task_name: str) -> Set[str]:
        """
        在 LineageAnalyzer.task_sources 中模糊查找指定任务的 SQL 上游表。

        【关键修复】task_sources 的 key 是完整路径（如 bigdata-operation-cost/.../xxx.sql），
        不能用短任务名精确匹配，需要用后缀/文件名模糊搜索。
        """
        task_sources = getattr(lineage_analyzer, 'task_sources', {})
        if not task_sources:
            return set()

        # 构造可能的 SQL 文件名后缀
        sql_filename = f"{task_name}.sql"
        name_without_job_prefix = task_name[4:] if task_name.startswith("job_") else task_name

        matched_key = None

        # 策略1：精确匹配（兼容 key 恰好是短名的情况）
        for cand in (sql_filename, task_name, f"{name_without_job_prefix}.sql"):
            if cand in task_sources:
                matched_key = cand
                break

        # 策略2：后缀匹配（key 以 xxx.sql 结尾，取最后一段文件名比较）
        if not matched_key:
            for key in task_sources.keys():
                key_basename = key.replace("\\", "/").split("/")[-1]
                if key_basename == sql_filename or key_basename == f"{name_without_job_prefix}.sql":
                    matched_key = key
                    break

        # 策略3：包含匹配（key 中包含任务主体名称）
        if not matched_key:
            base_body = task_name.replace("job_", "").replace(".job", "").replace(".sql", "")
            for key in task_sources.keys():
                if base_body in key and key.endswith(".sql"):
                    matched_key = key
                    break

        if matched_key:
            return set(task_sources.get(matched_key, []))
        return set()

    def check_missing_deps_from_sql(self, lineage_analyzer, task_name: str) -> Optional[DependencyCheckResult]:
        """
        【核心功能】结合 SQL 血缘分析 + 命名规则，检测任务的漏配依赖。
        规则 Section 3+5：
        - 同时检查 dependencies 和 cross_dependencies 列表
        - 漏配依赖以 cross_dependency 格式输出
        """
        base_result = self.check_task_dependency(task_name)
        if not base_result:
            return None

        job = self.job_files.get(task_name)
        if job and job.is_coordinator:
            base_result.skipped = True
            base_result.skipped_reason = "协调节点，不对应具体 SQL，不参与自动检测"
            base_result.suggestions.append(base_result.skipped_reason)
            return base_result

        sources = self._find_sql_task_sources(lineage_analyzer, task_name)
        if not sources:
            base_result.suggestions.append(
                "该任务在 SQL 血缘中未发现可关联的上游表，或该任务为数据源入口任务。"
            )
            return base_result

        # 已配置的：dependencies 中的 job 名 + cross_deps 中引用的 job 名
        configured_direct = set(base_result.direct_deps)
        configured_cross_jobs = self._extract_jobs_from_cross_deps(base_result.cross_deps)
        all_configured = configured_direct | configured_cross_jobs

        expected_upstream: Set[str] = set()       # 应有的上游 job 名
        external_list: List[str] = []
        inferred_list: List[str] = []
        multi_warnings: List[str] = []

        for src_table in sorted(sources):
            producers, is_external, warnings = self._resolve_table_producers(src_table, lineage_analyzer)
            multi_warnings.extend(warnings)

            if is_external:
                external_list.append(src_table)
                continue

            for producer in producers:
                if producer and producer != task_name:
                    expected_upstream.add(producer)
                    index = self._build_table_job_index(lineage_analyzer)
                    actual_producers = index.get(src_table, [])
                    if producer not in actual_producers:
                        inferred_list.append((src_table, producer))

        # 计算漏配（纯 job 名）
        missing_jobs = sorted(expected_upstream - all_configured)

        # 为漏配生成 cross_dependency 格式字符串
        missing_cross = []
        for mj in missing_jobs:
            cross_fmt = self._get_cross_dep_format(mj)
            if cross_fmt:
                missing_cross.append(cross_fmt)
            else:
                # 无法确定格式时，回退为纯 job 名（写入 dependencies）
                missing_cross.append(mj)

        # 填充结果
        base_result.expected_deps = sorted(expected_upstream)
        base_result.missing_deps = missing_jobs
        base_result.missing_cross_deps = missing_cross
        base_result.configured_cross_jobs = sorted(configured_cross_jobs & expected_upstream)
        base_result.external_deps = external_list
        base_result.inferred_deps = [f"{src} → {job}" for src, job in inferred_list]
        base_result.multi_producer_warnings = multi_warnings

        # 生成建议
        if missing_jobs:
            base_result.suggestions.append(
                f"根据 SQL 上游表分析，发现 **{len(missing_jobs)} 个漏配依赖**"
            )
        elif expected_upstream:
            base_result.suggestions.append("SQL 分析的所有上游依赖已正确配置 ✓")

        if configured_cross_jobs:
            base_result.suggestions.append(
                f"**{len(configured_cross_jobs)} 个依赖已在 cross_dependencies 中配置**"
            )

        if external_list:
            base_result.suggestions.append(
                f"**{len(external_list)} 个外部依赖**（ODS层/外部数据源，无需配置）"
            )

        if inferred_list:
            base_result.suggestions.append(
                f"**{len(inferred_list)} 个依赖由命名规则推导**（非实际SQL扫描）"
            )

        for w in multi_warnings:
            base_result.suggestions.append(w)

        return base_result

    def batch_check_missing_deps_from_sql(self, lineage_analyzer, limit: int = 500) -> List[DependencyCheckResult]:
        """
        批量检测所有任务的漏配依赖（包含协调节点和外部依赖的统计）

        Args:
            lineage_analyzer: 已扫描完成的 LineageAnalyzer 实例
            limit: 最大检测数量（避免超时）

        Returns:
            检测结果列表（包括有漏配的 + 有外部依赖的，按漏配数降序）
        """
        results = []
        checked = 0
        skipped_coordinator = 0

        for job_name in list(self.job_files.keys()):
            if checked >= limit:
                break
            checked += 1

            result = self.check_missing_deps_from_sql(lineage_analyzer, job_name)
            if not result:
                continue

            if result.skipped:
                skipped_coordinator += 1
                continue

            results.append(result)

        # 按漏配数量降序排列（无漏配的排最后）
        results.sort(key=lambda r: len(r.missing_deps), reverse=True)
        return results

    def auto_fix_all_missing(self, lineage_analyzer, dry_run: bool = False) -> Dict:
        """
        一键自动补全所有漏配依赖。
        规则 Section 5：漏配项写入 cross_dependencies，格式为 ${project.code}.${flow.name}.job_name
        """
        stats = {
            "total_checked": 0,
            "fixed": 0,
            "skipped_no_format": 0,
            "skipped_already_ok": 0,
            "errors": [],
            "details": []  # [(job_name, added_cross_deps), ...]
        }

        all_missing_results = self.batch_check_missing_deps_from_sql(lineage_analyzer)

        for result in all_missing_results:
            stats["total_checked"] += 1

            if not result.missing_cross_deps and not result.missing_deps:
                stats["skipped_already_ok"] += 1
                continue

            # 优先用 cross_dependencies 格式
            items_to_add = result.missing_cross_deps if result.missing_cross_deps else result.missing_deps

            if dry_run:
                stats["fixed"] += 1
                stats["details"].append((result.job_name, items_to_add.copy()))
                continue

            # 实际写入 — 漏配依赖写入 cross_dependencies
            if items_to_add:
                success, msg = self.add_dependency(
                    result.job_name,
                    cross_dependencies=items_to_add,
                    mode="append"
                )

                if success:
                    stats["fixed"] += 1
                    stats["details"].append((result.job_name, items_to_add.copy()))
                else:
                    stats["errors"].append(f"{result.job_name}: {msg}")
            else:
                stats["skipped_no_format"] += 1

        return stats

    def add_dependency(
        self,
        task_name: str,
        dependencies: Optional[List[str]] = None,
        cross_dependencies: Optional[List[str]] = None,
        mode: str = "append"
    ) -> Tuple[bool, str]:
        """添加依赖到任务（真实写入 .job 文件）"""
        if task_name not in self.job_files:
            return False, f"任务 '{task_name}' 不存在"

        job = self.job_files[task_name]
        job_path = job.job_path

        # 验证文件可写
        if not os.path.exists(job_path):
            return False, f"文件不存在: {job_path}"

        try:
            # 读取原文件（使用多种编码尝试）
            content = None
            for enc in ('utf-8', 'gbk', 'latin-1'):
                try:
                    with open(job_path, 'r', encoding=enc) as f:
                        content = f.read()
                    break
                except (UnicodeDecodeError, UnicodeError):
                    continue

            if content is None:
                return False, f"无法读取文件（编码问题）: {job_path}"

            # 用基于内容的方式重写，正确处理多行 \ 续写
            new_content = self._rewrite_key_value(content, 'dependencies', dependencies, mode)
            new_content = self._rewrite_key_value(new_content, 'cross_dependencies', cross_dependencies, mode)
            dep_added = dependencies is not None and ('dependencies=' in new_content or dependencies)
            cross_dep_added = cross_dependencies is not None and ('cross_dependencies=' in new_content or cross_dependencies)

            # 如果原文件没有对应行，追加到末尾
            if dependencies and 'dependencies=' not in new_content:
                new_content = new_content.rstrip('\n') + '\n' + f"dependencies={','.join(dependencies)}\n"
            if cross_dependencies and 'cross_dependencies=' not in new_content:
                new_content = new_content.rstrip('\n') + '\n' + f"cross_dependencies={','.join(cross_dependencies)}\n"

            # 写回文件
            with open(job_path, 'w', encoding='utf-8') as f:
                f.write(new_content)

            # 验证写入成功
            with open(job_path, 'r', encoding='utf-8') as f:
                verify_content = f.read()

            written_ok = True
            if dependencies:
                for d in dependencies:
                    if d and d not in verify_content:
                        written_ok = False
                        break
            if written_ok and cross_dependencies:
                for d in cross_dependencies:
                    if d and d not in verify_content:
                        written_ok = False
                        break
            if written_ok and cross_dependencies:
                for d in cross_dependencies:
                    if d and d not in verify_content:
                        written_ok = False
                        break

            if not written_ok:
                return False, f"写入验证失败，文件可能被锁定或权限不足: {job_path}"

            # 更新内存数据
            if dependencies:
                if mode == "replace":
                    job.dependencies = dependencies.copy()
                else:
                    for d in dependencies:
                        if d and d not in job.dependencies:
                            job.dependencies.append(d)
                job.has_dependencies = len(job.dependencies) > 0

            if cross_dependencies:
                if mode == "replace":
                    job.cross_dependencies = cross_dependencies.copy()
                else:
                    for d in cross_dependencies:
                        if d and d not in job.cross_dependencies:
                            job.cross_dependencies.append(d)
                job.has_cross_dependencies = len(job.cross_dependencies) > 0

            return True, f"成功更新任务 '{task_name}' 的依赖配置（已写入文件）"

        except PermissionError:
            return False, f"权限不足，无法写入文件: {job_path}"
        except OSError as e:
            return False, f"系统错误: {str(e)}"
        except Exception as e:
            return False, f"更新失败 ({type(e).__name__}): {str(e)}"

    @staticmethod
    def _rewrite_key_value(content: str, key: str, new_items: Optional[List[str]], mode: str) -> str:
        """
        在 .job 文件内容中修改指定 key 的值，正确处理多行 \\ 续写。

        策略：用正则定位 key= 起始位置，然后计算多行值结束位置，
        整块替换为单行新值。
        """
        if new_items is None:
            return content

        # 正则找到 key= 的起始行
        pattern = re.compile(r'^(' + re.escape(key) + r'=)', re.MULTILINE)
        match = pattern.search(content)
        if not match:
            return content

        start_pos = match.start()  # key= 所在行的起始位置
        value_start = match.end()  # 值内容的起始位置

        # 从 value_start 开始逐行扫描，找到多行值的结束位置
        lines_from_value = content[value_start:].splitlines(True)
        total_len = 0
        for line in lines_from_value:
            total_len += len(line)
            line_stripped = line.rstrip()
            # 如果这行不以 \ 结尾，说明是值的最后一行
            if not line_stripped.endswith('\\'):
                break

        end_pos = value_start + total_len  # 多行值的结束位置（含末尾 \n）

        # 解析现有完整值
        existing_raw = content[value_start:end_pos]
        existing_items = []
        # 清理续行符后按逗号分割
        cleaned = existing_raw.replace('\\', '').replace('\n', ' ').replace('\r', '')
        for item in cleaned.split(','):
            item = item.strip()
            if item:
                existing_items.append(item)

        # 根据 mode 决定最终值
        if mode == "replace":
            final_items = new_items
        else:
            final_items = list(existing_items)
            for item in new_items:
                if item and item not in final_items:
                    final_items.append(item)

        # 整块替换为单行
        new_line = f"{key}={','.join(final_items)}\n"
        return content[:start_pos] + new_line + content[end_pos:]

    def find_missing_dependencies(self) -> List[DependencyCheckResult]:
        """查找完全没有依赖配置的任务"""
        missing = []
        for job_name, job in self.job_files.items():
            if not job.has_dependencies and not job.has_cross_dependencies:
                if not any(keyword in job_name.lower() for keyword in
                          ('distcp', 'insert_ods', 'ods_', 'source_')):
                    result = self._build_check_result(job)
                    result.suggestions.append("该任务没有任何依赖配置，建议检查是否应该添加依赖")
                    missing.append(result)
        return missing

    def get_all_jobs_summary(self) -> Dict:
        """获取摘要统计"""
        summary = {
            "total": len(self.job_files),
            "with_dependencies": 0,
            "with_cross_dependencies": 0,
            "without_any_dependency": 0,
            "jobs": []
        }
        for _, job in self.job_files.items():
            if job.has_dependencies:
                summary["with_dependencies"] += 1
            if job.has_cross_dependencies:
                summary["with_cross_dependencies"] += 1
            if not job.has_dependencies and not job.has_cross_dependencies:
                summary["without_any_dependency"] += 1
                summary["jobs"].append({"name": job.job_name, "path": job.job_path})
        return summary


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Azkaban .job 依赖分析器')
    parser.add_argument('-p', '--path', default='D:\\Git', help='项目路径')
    parser.add_argument('-t', '--task', help='检测指定任务')
    parser.add_argument('--find-missing', action='store_true', help='查找无依赖任务')
    parser.add_argument('--summary', action='store_true', help='显示摘要')
    args = parser.parse_args()

    a = JobDependencyAnalyzer(args.path)
    c = a.scan_project()
    print(f"扫描完成，共发现 {c} 个 .job 文件")

    if args.task:
        r = a.check_task_dependency(args.task)
        if r:
            print(f"\n任务: {r.job_name} | 直接依赖: {r.direct_deps} | 跨流: {r.cross_deps}")
        else:
            print(f"未找到: {args.task}")
    if args.find_missing:
        m = a.find_missing_dependencies()
        print(f"\n无依赖任务 ({len(m)} 个): {[x.job_name for x in m[:20]]}")
    if args.summary:
        s = a.get_all_jobs_summary()
        print(f"\n总:{s['total']} 有直依:{s['with_dependencies']} 有跨依:{s['with_cross_dependencies']} 无依:{s['without_any_dependency']}")


if __name__ == '__main__':
    main()
