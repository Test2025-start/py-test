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
    # 新增：漏配的依赖（SQL分析出应该有但 .job 中没有的）
    missing_deps: List[str] = field(default_factory=list)
    # SQL 分析出的应有依赖（基于上游表 → 产出表任务）
    expected_deps: List[str] = field(default_factory=list)


class JobDependencyAnalyzer:
    """.job 文件依赖分析器"""

    def __init__(self, project_path: str = "."):
        self.project_path = os.path.abspath(project_path)
        self.job_files: Dict[str, JobDependency] = {}  # job_name -> JobDependency
        self.all_job_names: Set[str] = set()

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

        # 解析 dependencies
        dependencies = []
        dep_match = re.search(r'^dependencies=(.+)$', content, re.MULTILINE)
        if dep_match:
            dep_str = dep_match.group(1).strip()
            if dep_str:
                dependencies = [d.strip() for d in dep_str.split(',') if d.strip()]

        # 解析 cross_dependencies
        cross_dependencies = []
        cross_dep_match = re.search(r'^cross_dependencies=(.+)$', content, re.MULTILINE)
        if cross_dep_match:
            cross_dep_str = cross_dep_match.group(1).strip()
            if cross_dep_str:
                cross_dependencies = [d.strip() for d in cross_dep_str.split(',') if d.strip()]

        return JobDependency(
            job_name=job_name,
            job_path=file_path,
            dependencies=dependencies,
            cross_dependencies=cross_dependencies,
            has_dependencies=len(dependencies) > 0,
            has_cross_dependencies=len(cross_dependencies) > 0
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
        【核心功能】结合 SQL 血缘分析，检测任务的漏配依赖

        逻辑：
        1. 从 LineageAnalyzer 获取该任务的 source_tables（SQL 中的上游表）
        2. 通过 table_tasks 找到产出这些表的上游任务名
        3. 与 .job 文件中的 dependencies 对比
        4. 输出漏配的依赖列表
        """
        # 先获取基础的 .job 检测结果
        base_result = self.check_task_dependency(task_name)
        if not base_result:
            return None

        # 用模糊匹配查找 SQL 任务的上游表（修复：支持完整路径 key）
        sources = self._find_sql_task_sources(lineage_analyzer, task_name)

        expected_upstream_tasks: Set[str] = set()
        table_tasks = getattr(lineage_analyzer, 'table_tasks', {})

        # 对于每个源表，找出产出该表的任务（即上游任务）
        for src_table in sources:
            producers = table_tasks.get(src_table, [])
            for producer in producers:
                # 将 .sql 任务路径转换为短 .job 任务名
                job_task_name = producer.replace(".sql", "").replace("\\", "/").split("/")[-1]
                if job_task_name and job_task_name != task_name:
                    expected_upstream_tasks.add(job_task_name)

        # 计算漏配：期望有但没有在 .job 中配置的
        configured_deps = set(base_result.direct_deps)
        missing = sorted(expected_upstream_tasks - configured_deps)

        base_result.expected_deps = sorted(expected_upstream_tasks)
        base_result.missing_deps = missing

        if missing:
            base_result.suggestions.append(
                f"根据 SQL 上游表分析，发现 **{len(missing)} 个漏配依赖**"
            )
        elif expected_upstream_tasks and not missing:
            base_result.suggestions.append("SQL 分析的所有上游依赖已正确配置 ✓")

        return base_result

    def batch_check_missing_deps_from_sql(self, lineage_analyzer, limit: int = 500) -> List[DependencyCheckResult]:
        """
        批量检测所有任务的漏配依赖

        Args:
            lineage_analyzer: 已扫描完成的 LineageAnalyzer 实例
            limit: 最大检测数量（避免超时）

        Returns:
            有漏配依赖的结果列表
        """
        results_with_missing = []
        checked = 0

        for job_name in list(self.job_files.keys()):
            if checked >= limit:
                break
            checked += 1

            result = self.check_missing_deps_from_sql(lineage_analyzer, job_name)
            if result and result.missing_deps:
                results_with_missing.append(result)

        # 按漏配数量降序排列
        results_with_missing.sort(key=lambda r: len(r.missing_deps), reverse=True)
        return results_with_missing

    def auto_fix_all_missing(self, lineage_analyzer, dry_run: bool = False) -> Dict:
        """
        一键自动补全所有漏配依赖

        Args:
            lineage_analyzer: 已扫描完成的 LineageAnalyzer 实例
            dry_run: True 只预览不写入，False 实际写入文件

        Returns:
            统计结果字典
        """
        stats = {
            "total_checked": 0,
            "fixed": 0,
            "skipped_no_sql": 0,
            "skipped_already_ok": 0,
            "errors": [],
            "details": []  # [(job_name, added_deps), ...]
        }

        all_missing_results = self.batch_check_missing_deps_from_sql(lineage_analyzer)

        for result in all_missing_results:
            stats["total_checked"] += 1

            if not result.missing_deps:
                stats["skipped_already_ok"] += 1
                continue

            if dry_run:
                stats["fixed"] += 1
                stats["details"].append((result.job_name, result.missing_deps.copy()))
                continue

            # 实际写入
            success, msg = self.add_dependency(
                result.job_name,
                dependencies=result.missing_deps,
                mode="append"
            )

            if success:
                stats["fixed"] += 1
                stats["details"].append((result.job_name, result.missing_deps.copy()))
            else:
                stats["errors"].append(f"{result.job_name}: {msg}")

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

            lines = content.splitlines(True)  # keep line endings
            new_lines = []
            dep_added = False
            cross_dep_added = False

            for line in lines:
                stripped = line.strip()

                if dependencies and stripped.startswith('dependencies='):
                    if mode == "replace":
                        new_lines.append(f"dependencies={','.join(dependencies)}\n")
                    else:
                        existing = [d.strip() for d in stripped[12:].split(',') if d.strip()]
                        for d in dependencies:
                            if d and d not in existing:
                                existing.append(d)
                        new_lines.append(f"dependencies={','.join(existing)}\n")
                    dep_added = True

                elif cross_dependencies and stripped.startswith('cross_dependencies='):
                    if mode == "replace":
                        new_lines.append(f"cross_dependencies={','.join(cross_dependencies)}\n")
                    else:
                        existing = [d.strip() for d in stripped[19:].split(',') if d.strip()]
                        for d in cross_dependencies:
                            if d and d not in existing:
                                existing.append(d)
                        new_lines.append(f"cross_dependencies={','.join(existing)}\n")
                    cross_dep_added = True
                else:
                    new_lines.append(line)

            # 如果原文件没有对应行，追加到末尾
            if dependencies and not dep_added:
                new_lines.append(f"dependencies={','.join(dependencies)}\n")
            if cross_dependencies and not cross_dep_added:
                new_lines.append(f"cross_dependencies={','.join(cross_dependencies)}\n")

            # 写回文件
            with open(job_path, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)

            # 验证写入成功
            with open(job_path, 'r', encoding='utf-8') as f:
                verify_content = f.read()

            written_ok = True
            if dependencies:
                for d in dependencies:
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
