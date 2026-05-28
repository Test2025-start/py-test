#!/usr/bin/env python3
"""
Azkaban Job 依赖检测与自动配置工具

功能：
  1. 扫描 .sql 文件，提取表血缘关系（目标表、源表）
  2. 扫描 .job 文件，解析现有 dependencies
  3. 构建「表 → 产出该表的 Job」反向索引
  4. 交叉对比：哪些源表对应的 Job 未在 dependencies 中配置
  5. 支持交互式勾选缺失依赖，一键写回 .job 文件

用法：
  python dependency_checker.py --sql-dir <SQL目录> --job-dir <Job目录> [--fix]

示例：
  python dependency_checker.py --sql-dir D:/Git/bigdata-operation-cost --job-dir D:/Git/bigdata-operation-cost
  python dependency_checker.py --sql-dir D:/Git/bigdata-operation-cost --job-dir D:/Git/bigdata-operation-cost --fix
"""

import argparse
import os
import re
import sys
from collections import defaultdict
from pathlib import Path


# ============================================================
# SQL 解析：提取目标表 & 源表
# ============================================================

def _strip_sql_comments(sql: str) -> str:
    """移除 SQL 中的单行注释(--)和块注释(/* */)，以及单引号字符串内容。"""
    sql = re.sub(r'--[^\n]*', '', sql)
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
    sql = re.sub(r"'[^']*'", "''", sql)
    sql = re.sub(r'"[^"]*"', '""', sql)
    return sql


def _normalize_table(table: str) -> str:
    """统一表名格式：去除反引号、多余空格、转小写。"""
    return table.strip().strip('`').lower()


def extract_tables_from_sql(file_path: str) -> dict:
    """
    从 SQL 文件提取血缘关系。

    Returns:
        {
            "target": "db.table" | None,
            "sources": ["db.table", ...]
        }
    """
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        raw_sql = f.read()

    sql = _strip_sql_comments(raw_sql)

    target = None
    sources = []

    # 目标表：INSERT [OVERWRITE|INTO] TABLE db.table
    target_match = re.search(
        r'INSERT\s+(?:OVERWRITE|INTO)\s+TABLE\s+(\w+\.\w+)',
        sql, re.IGNORECASE
    )
    if target_match:
        target = _normalize_table(target_match.group(1))

    # 源表：FROM db.table [alias] 或 JOIN db.table [alias]
    # 使用 finditer 避免重复，同时排除 INSERT 行已匹配的目标表
    source_pattern = re.compile(
        r'(?:FROM|JOIN)\s+(\w+\.\w+)',
        re.IGNORECASE
    )
    seen = set()
    for m in source_pattern.finditer(sql):
        tbl = _normalize_table(m.group(1))
        if tbl not in seen:
            seen.add(tbl)
            sources.append(tbl)

    # 源表中排除目标表自身（自引用场景）
    if target and target in sources:
        sources.remove(target)

    return {"target": target, "sources": sources, "file": file_path}


# ============================================================
# .job 文件解析
# ============================================================

def parse_job_file(file_path: str) -> dict:
    """
    解析 .job 文件。

    Returns:
        {
            "type": "command" | None,
            "dependencies": ["job_a", "job_b", ...],
            "file": file_path
        }
    """
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    result = {"type": None, "dependencies": [], "file": file_path}

    for line in content.splitlines():
        line = line.strip()
        if '=' not in line:
            continue
        key, _, value = line.partition('=')
        key = key.strip()
        value = value.strip()
        if key == 'type':
            result["type"] = value
        elif key == 'dependencies':
            if value:
                result["dependencies"] = [
                    d.strip() for d in value.split(',') if d.strip()
                ]

    return result


def write_job_dependencies(file_path: str, dependencies: list[str]) -> None:
    """将依赖列表写回 .job 文件（原地更新 dependencies 行）。"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()

    new_deps_line = f"dependencies={','.join(dependencies)}\n"
    found = False

    for i, line in enumerate(lines):
        if line.startswith('dependencies=') or line.startswith('dependencies ='):
            lines[i] = new_deps_line
            found = True
            break

    if not found:
        # 在 type 行之后插入
        inserted = False
        for i, line in enumerate(lines):
            if line.startswith('type='):
                lines.insert(i + 1, new_deps_line)
                inserted = True
                break
        if not inserted:
            lines.append(new_deps_line)

    with open(file_path, 'w', encoding='utf-8', errors='ignore') as f:
        f.writelines(lines)


# ============================================================
# 表 → Job 反向索引
# ============================================================

def build_table_job_index(sql_files: list[str]) -> dict[str, str]:
    """
    构建 {表名: job名} 的索引。
    通过解析所有 SQL 文件的目标表，建立「哪个 Job 产出这张表」的映射。
    """
    index = {}
    conflicts = []

    for f in sql_files:
        result = extract_tables_from_sql(f)
        target = result["target"]
        if not target:
            continue

        # 从文件名推导 job 名：去掉 .sql 后缀即为 job 名
        job_name = Path(f).stem  # 不含扩展名的文件名

        if target in index and index[target] != job_name:
            conflicts.append((target, index[target], job_name))
        index[target] = job_name

    if conflicts:
        print(f"\n[WARNING] 以下表被多个 SQL 产出（保留最后一个）:")
        for tbl, j1, j2 in conflicts:
            print(f"  {tbl} ← {j1} / {j2}")

    return index


# ============================================================
# 依赖检测核心逻辑
# ============================================================

def find_sql_job_pairs(sql_dir: str, job_dir: str) -> list[dict]:
    """
    找到 (SQL文件, Job文件) 的配对。

    匹配规则：SQL 文件名（不含扩展名）== Job 文件名（不含扩展名）
    """
    sql_files = {}
    for root, _, files in os.walk(sql_dir):
        for f in files:
            if f.endswith('.sql'):
                name = Path(f).stem
                full = os.path.join(root, f)
                if name not in sql_files:
                    sql_files[name] = full

    job_files = {}
    for root, _, files in os.walk(job_dir):
        for f in files:
            if f.endswith('.job'):
                name = Path(f).stem
                full = os.path.join(root, f)
                if name not in job_files:
                    job_files[name] = full

    pairs = []
    for name, sql_path in sql_files.items():
        if name in job_files:
            pairs.append({
                "name": name,
                "sql_path": sql_path,
                "job_path": job_files[name],
            })

    return pairs


def check_dependencies(pairs: list[dict], table_job_index: dict[str, str]) -> list[dict]:
    """
    对每对 (SQL, Job) 执行依赖检测。

    Returns:
        [
            {
                "name": "job_xxx",
                "sql_path": "...",
                "job_path": "...",
                "target_table": "db.tbl",
                "source_tables": ["db.src1", ...],
                "configured_deps": [...],   # 已在 dependencies 中的来源 Job
                "missing_deps": [           # 缺少的来源 Job
                    {"source_table": "db.src", "expected_job": "job_yyy"},
                    ...
                ],
                "external_deps": [          # 找不到产出 Job 的外部表
                    "ods_xxx.o_table",
                    ...
                ],
            },
            ...
        ]
    """
    results = []

    for pair in pairs:
        sql_info = extract_tables_from_sql(pair["sql_path"])
        job_info = parse_job_file(pair["job_path"])

        source_tables = sql_info["sources"]
        existing_deps = set(job_info["dependencies"])

        configured = []
        missing = []
        external = []

        for src_tbl in source_tables:
            expected_job = table_job_index.get(src_tbl)
            if expected_job is None:
                external.append(src_tbl)
            elif expected_job in existing_deps:
                configured.append({"source_table": src_tbl, "job": expected_job})
            else:
                missing.append({"source_table": src_tbl, "expected_job": expected_job})

        results.append({
            "name": pair["name"],
            "sql_path": pair["sql_path"],
            "job_path": pair["job_path"],
            "target_table": sql_info["target"],
            "source_tables": source_tables,
            "configured_deps": configured,
            "missing_deps": missing,
            "external_deps": external,
        })

    return results


# ============================================================
# 输出报告
# ============================================================

def print_report(results: list[dict]) -> None:
    """打印完整的依赖检测报告。"""
    total_missing = sum(len(r["missing_deps"]) for r in results)
    total_configured = sum(len(r["configured_deps"]) for r in results)
    total_external = sum(len(r["external_deps"]) for r in results)
    total_jobs = len(results)

    print("\n" + "=" * 70)
    print(f"  依赖检测报告")
    print(f"  共检测 {total_jobs} 个 Job")
    print(f"  已配置依赖: {total_configured}  |  缺失依赖: {total_missing}  |  外部依赖: {total_external}")
    print("=" * 70)

    for r in results:
        has_issue = r["missing_deps"] or r["external_deps"]
        marker = "[!]" if has_issue else "[OK]"
        print(f"\n{marker} Job: {r['name']}")
        print(f"    SQL:  {r['sql_path']}")
        print(f"    Job:  {r['job_path']}")
        print(f"    产出表: {r['target_table']}")

        if r["configured_deps"]:
            print(f"    已配置依赖 ({len(r['configured_deps'])}):")
            for d in r["configured_deps"]:
                print(f"      ✓ {d['source_table']} → {d['job']}")

        if r["missing_deps"]:
            print(f"    缺失依赖 ({len(r['missing_deps'])}):")
            for i, d in enumerate(r["missing_deps"]):
                print(f"      ✗ [{i}] {d['source_table']} → 需添加: {d['expected_job']}")

        if r["external_deps"]:
            print(f"    外部依赖 ({len(r['external_deps'])}，不在本项目范围内):")
            for d in r["external_deps"]:
                print(f"      ? {d}")

    print("\n" + "-" * 70)
    if total_missing > 0:
        print(f"  共 {total_missing} 个缺失依赖，使用 --fix 进入交互式修复模式")
    else:
        print(f"  所有依赖已配置完毕 ✓")
    print("-" * 70)


# ============================================================
# 交互式修复
# ============================================================

def _select_missing_deps(results: list[dict]) -> dict[str, list[str]]:
    """
    交互式选择要添加的依赖。

    Returns:
        {job_path: [job_name_to_add, ...]}
    """
    print("\n" + "=" * 70)
    print("  交互式依赖修复")
    print("  输入编号选择要添加的依赖，多个编号用逗号分隔")
    print("  输入 a 全选，输入 q 跳过，输入 s 开始写入")
    print("=" * 70)

    # 收集所有缺失依赖，分配全局编号
    all_missing = []  # [(global_idx, result_idx, dep_idx, dep_info)]
    idx = 0
    for ri, r in enumerate(results):
        for di, d in enumerate(r["missing_deps"]):
            all_missing.append((idx, ri, di, d))
            idx += 1

    if not all_missing:
        print("没有缺失的依赖需要处理。")
        return {}

    selected = set()

    for gid, ri, di, d in all_missing:
        r = results[ri]
        print(f"\n  [{gid}] {r['name']}")
        print(f"      源表: {d['source_table']}  →  需添加: {d['expected_job']}")

    print(f"\n  共 {len(all_missing)} 个缺失依赖")
    choice = input("  请输入要添加的编号（逗号分隔 / a=全选 / q=跳过）: ").strip()

    if choice.lower() == 'q':
        return {}
    elif choice.lower() == 'a':
        for gid, _, _, _ in all_missing:
            selected.add(gid)
    else:
        try:
            parts = [c.strip() for c in choice.split(',')]
            for p in parts:
                n = int(p)
                if 0 <= n < len(all_missing):
                    selected.add(n)
                else:
                    print(f"  忽略无效编号: {n}")
        except ValueError:
            print("  输入无效，跳过。")
            return {}

    # 按 job_path 聚拢
    fix_map = defaultdict(list)
    for gid, ri, di, d in all_missing:
        if gid in selected:
            fix_map[results[ri]["job_path"]].append(d["expected_job"])

    return dict(fix_map)


def apply_fixes(fix_map: dict[str, list[str]]) -> None:
    """将选中的依赖追加写入对应 .job 文件。"""
    for job_path, new_deps in fix_map.items():
        job_info = parse_job_file(job_path)
        existing = set(job_info["dependencies"])
        added = [d for d in new_deps if d not in existing]
        if not added:
            continue

        merged = job_info["dependencies"] + added
        write_job_dependencies(job_path, merged)
        print(f"  ✓ {Path(job_path).name}: 添加了 {len(added)} 个依赖: {', '.join(added)}")

    # 去重统计
    total_added = sum(
        len([d for d in deps if d not in set(parse_job_file(jp)["dependencies"])])
        for jp, deps in fix_map.items()
    )
    print(f"\n  写入完成。")


# ============================================================
# 主入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Azkaban Job 依赖检测与自动配置工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        '--sql-dir', required=True,
        help='SQL 文件所在根目录（会递归扫描所有 .sql 文件）'
    )
    parser.add_argument(
        '--job-dir', required=True,
        help='.job 文件所在根目录（会递归扫描所有 .job 文件）'
    )
    parser.add_argument(
        '--fix', action='store_true',
        help='进入交互式修复模式，勾选缺失依赖并写入 .job 文件'
    )
    args = parser.parse_args()

    sql_dir = os.path.abspath(args.sql_dir)
    job_dir = os.path.abspath(args.job_dir)

    if not os.path.isdir(sql_dir):
        print(f"[ERROR] SQL 目录不存在: {sql_dir}")
        sys.exit(1)
    if not os.path.isdir(job_dir):
        print(f"[ERROR] Job 目录不存在: {job_dir}")
        sys.exit(1)

    # Step 1: 找到所有 SQL-Job 配对
    pairs = find_sql_job_pairs(sql_dir, job_dir)
    if not pairs:
        print("[WARNING] 未找到任何 (SQL, Job) 配对。"
              "请确认 SQL 文件和 .job 文件的文件名一致。")
        sys.exit(0)

    print(f"[INFO] 找到 {len(pairs)} 对 (SQL, Job) 匹配")

    # Step 2: 收集所有 SQL 文件并构建表→Job 索引
    all_sql = []
    for root, _, files in os.walk(sql_dir):
        for f in files:
            if f.endswith('.sql'):
                all_sql.append(os.path.join(root, f))

    table_job_index = build_table_job_index(all_sql)
    print(f"[INFO] 构建表→Job 索引: {len(table_job_index)} 条记录")

    # Step 3: 执行依赖检测
    results = check_dependencies(pairs, table_job_index)

    # Step 4: 输出报告
    print_report(results)

    # Step 5: 交互式修复（可选）
    if args.fix:
        fix_map = _select_missing_deps(results)
        if fix_map:
            apply_fixes(fix_map)
        else:
            print("  未选择任何依赖，跳过写入。")


if __name__ == '__main__':
    main()
