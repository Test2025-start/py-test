#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
数据血缘分析工具
支持输入目标表名，递归找出上游所有表及对应的任务
"""

import os
import re
import json
from collections import defaultdict
from typing import Dict, List, Set, Tuple, Optional


class LineageAnalyzer:
    """数据血缘分析器"""
    
    def __init__(self, project_path: str = "."):
        """
        初始化血缘分析器
        
        Args:
            project_path: 项目根目录路径
        """
        self.project_path = os.path.abspath(project_path)
        # 表依赖关系: {目标表: [源表列表]}
        self.table_dependencies: Dict[str, Set[str]] = defaultdict(set)
        # 表对应的任务: {表名: [任务文件列表]}
        self.table_tasks: Dict[str, List[str]] = defaultdict(list)
        # 所有发现的表
        self.all_tables: Set[str] = set()
        
    def parse_sql_file(self, file_path: str) -> List[Tuple[str, Set[str]]]:
        """
        解析SQL文件，提取表依赖关系
        
        Args:
            file_path: SQL文件路径
            
        Returns:
            [(目标表, {源表集合}), ...]
        """
        dependencies = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='gbk') as f:
                content = f.read()
        except Exception as e:
            print(f"读取文件失败 {file_path}: {e}")
            return dependencies
            
        # 移除注释
        content = self._remove_comments(content)
        
        # 解析INSERT INTO语句
        # 只抓取带有“库.表”格式的物理表，避免把CTE等单段名字当成表
        insert_pattern = r'INSERT\s+(?:INTO\s+|OVERWRITE\s+(?:TABLE\s+)?)?(\w+\.\w+(?:\.\w+)*)'
        
        # 解析CREATE TABLE AS SELECT语句
        ctas_pattern = r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+\.\w+(?:\.\w+)*)\s+AS'
        
        # 解析FROM子句中的表（同样只保留带库名的物理表）
        from_pattern = r'FROM\s+(\w+\.\w+(?:\.\w+)*)'
        
        # 解析JOIN子句中的表
        join_pattern = r'JOIN\s+(\w+\.\w+(?:\.\w+)*)'
        
        # 查找所有INSERT/CTAS语句确定目标表
        target_tables = []
        for match in re.finditer(insert_pattern, content, re.IGNORECASE):
            target_tables.append(match.group(1).lower())
        for match in re.finditer(ctas_pattern, content, re.IGNORECASE):
            target_tables.append(match.group(1).lower())
            
        # 查找所有源表
        source_tables = set()
        for match in re.finditer(from_pattern, content, re.IGNORECASE):
            table = match.group(1).lower()
            # 排除一些SQL关键字
            if table not in ['select', 'dual', 'values']:
                source_tables.add(table)
                
        for match in re.finditer(join_pattern, content, re.IGNORECASE):
            table = match.group(1).lower()
            source_tables.add(table)
            
        # 建立依赖关系
        for target in target_tables:
            # 源表不应包含目标表自身
            sources = source_tables - {target}
            if sources:
                dependencies.append((target, sources))
                
        return dependencies
    
    def _remove_comments(self, sql: str) -> str:
        """移除SQL中的注释"""
        # 移除单行注释
        sql = re.sub(r'--.*$', '', sql, flags=re.MULTILINE)
        # 移除多行注释
        sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
        return sql
    
    def parse_config_file(self, file_path: str) -> None:
        """
        解析配置文件（JSON格式）定义的表依赖关系
        
        配置文件格式:
        {
            "tasks": [
                {
                    "name": "任务名称",
                    "target_table": "目标表",
                    "source_tables": ["源表1", "源表2"]
                }
            ]
        }
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                
            for task in config.get('tasks', []):
                target = task.get('target_table', '').lower()
                sources = [s.lower() for s in task.get('source_tables', [])]
                task_name = task.get('name', file_path)
                
                if target:
                    self.table_dependencies[target].update(sources)
                    self.table_tasks[target].append(task_name)
                    self.all_tables.add(target)
                    self.all_tables.update(sources)
                    
        except Exception as e:
            print(f"解析配置文件失败 {file_path}: {e}")
    
    def scan_project(self, extensions: List[str] = None) -> None:
        """
        扫描项目目录，解析所有SQL文件和配置文件
        
        Args:
            extensions: 要扫描的文件扩展名列表，默认['.sql', '.hql', '.json']
        """
        if extensions is None:
            extensions = ['.sql', '.hql', '.json']
            
        print(f"正在扫描项目目录: {self.project_path}")
        
        for root, dirs, files in os.walk(self.project_path):
            # 跳过隐藏目录和构建输出目录
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('target', 'node_modules', '__pycache__')]
            
            for file in files:
                file_lower = file.lower()
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, self.project_path)
                
                if file_lower.endswith('.json') and 'lineage' in file_lower:
                    self.parse_config_file(file_path)
                elif any(file_lower.endswith(ext) for ext in ['.sql', '.hql']):
                    deps = self.parse_sql_file(file_path)
                    for target, sources in deps:
                        self.table_dependencies[target].update(sources)
                        self.table_tasks[target].append(rel_path)
                        self.all_tables.add(target)
                        self.all_tables.update(sources)
                        
        print(f"扫描完成，共发现 {len(self.all_tables)} 张表")
    
    def get_upstream_tables(self, table_name: str) -> Dict[str, dict]:
        """
        使用BFS获取指定表的所有上游表
        
        Args:
            table_name: 目标表名
            
        Returns:
            {表名: {"level": 层级, "tasks": [任务列表]}}
        """
        table_name = table_name.lower()
        result = {}
        visited = {table_name}
        # BFS队列: [(当前表, 层级)]
        queue = [(table_name, 0)]
        
        while queue:
            current, level = queue.pop(0)
            direct_upstream = self.table_dependencies.get(current, set())
            
            for upstream_table in direct_upstream:
                if upstream_table not in visited:
                    visited.add(upstream_table)
                    tasks = self.table_tasks.get(upstream_table, [])
                    result[upstream_table] = {
                        "level": level + 1,
                        "tasks": tasks,
                        "downstream": [current]
                    }
                    queue.append((upstream_table, level + 1))
                        
        return result
    
    def get_downstream_tables(self, table_name: str) -> Dict[str, dict]:
        """
        使用BFS获取指定表的所有下游表
        
        Args:
            table_name: 目标表名
            
        Returns:
            {表名: {"level": 层级, "tasks": [任务列表]}}
        """
        table_name = table_name.lower()
        result = {}
        visited = {table_name}
        # BFS队列: [(当前表, 层级)]
        queue = [(table_name, 0)]
        
        while queue:
            current, level = queue.pop(0)
            # 查找哪些表依赖当前表
            for target, sources in self.table_dependencies.items():
                if current in sources and target not in visited:
                    visited.add(target)
                    tasks = self.table_tasks.get(target, [])
                    result[target] = {
                        "level": level + 1,
                        "tasks": tasks,
                        "upstream": [current]
                    }
                    queue.append((target, level + 1))
                        
        return result
    
    def analyze_lineage(self, table_name: str) -> dict:
        """
        完整分析指定表的血缘关系
        
        Args:
            table_name: 目标表名
            
        Returns:
            完整的血缘分析结果
        """
        table_name = table_name.lower()
        
        upstream = self.get_upstream_tables(table_name)
        downstream = self.get_downstream_tables(table_name)
        
        return {
            "target_table": table_name,
            "tasks": self.table_tasks.get(table_name, []),
            "direct_sources": list(self.table_dependencies.get(table_name, set())),
            "upstream_tables": upstream,
            "upstream_count": len(upstream),
            "downstream_tables": downstream,
            "downstream_count": len(downstream)
        }
    
    def print_lineage_tree(self, table_name: str, direction: str = "upstream") -> None:
        """
        打印血缘树形结构
        
        Args:
            table_name: 目标表名
            direction: 方向，upstream(上游) 或 downstream(下游)
        """
        table_name = table_name.lower()
        
        print(f"\n{'='*60}")
        print(f"表 [{table_name}] 的{('上游' if direction == 'upstream' else '下游')}血缘分析")
        print(f"{'='*60}")
        
        if direction == "upstream":
            tables = self.get_upstream_tables(table_name)
        else:
            tables = self.get_downstream_tables(table_name)
            
        if not tables:
            print(f"未找到{('上游' if direction == 'upstream' else '下游')}依赖表")
            return
            
        # 按层级分组
        by_level = defaultdict(list)
        for tbl, info in tables.items():
            by_level[info["level"]].append((tbl, info))
            
        # 打印树形结构
        for level in sorted(by_level.keys()):
            print(f"\n第 {level} 层:")
            print("-" * 40)
            for tbl, info in by_level[level]:
                tasks_str = ", ".join(info["tasks"]) if info["tasks"] else "无对应任务"
                print(f"  - {tbl}")
                print(f"    任务: {tasks_str}")
                
        print(f"\n共 {len(tables)} 张{('上游' if direction == 'upstream' else '下游')}表")
    
    def export_to_json(self, table_name: str, output_file: str) -> None:
        """
        导出血缘分析结果到JSON文件
        
        Args:
            table_name: 目标表名
            output_file: 输出文件路径
        """
        result = self.analyze_lineage(table_name)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
            
        print(f"血缘分析结果已导出到: {output_file}")
    
    def generate_dot_graph(self, table_name: str, direction: str = "both") -> str:
        """
        生成Graphviz DOT格式的血缘图
        
        Args:
            table_name: 目标表名
            direction: both/upstream/downstream
            
        Returns:
            DOT格式字符串
        """
        table_name = table_name.lower()
        
        dot_lines = [
            "digraph lineage {",
            "    rankdir=LR;",
            "    node [shape=box, style=filled];",
            f'    "{table_name}" [fillcolor=lightblue, label="{table_name}\\n(目标表)"];'
        ]
        
        edges = set()
        
        if direction in ["both", "upstream"]:
            upstream = self.get_upstream_tables(table_name)
            for tbl in upstream:
                dot_lines.append(f'    "{tbl}" [fillcolor=lightgreen];')
            
            # 添加边
            direct = self.table_dependencies.get(table_name, set())
            for src in direct:
                edges.add(f'    "{src}" -> "{table_name}";')
                
            for tbl, info in upstream.items():
                for src in self.table_dependencies.get(tbl, set()):
                    if src in upstream:
                        edges.add(f'    "{src}" -> "{tbl}";')
                        
        if direction in ["both", "downstream"]:
            downstream = self.get_downstream_tables(table_name)
            for tbl in downstream:
                dot_lines.append(f'    "{tbl}" [fillcolor=lightyellow];')
                
            # 添加边
            for tbl in downstream:
                if table_name in self.table_dependencies.get(tbl, set()):
                    edges.add(f'    "{table_name}" -> "{tbl}";')
                    
            for tbl, info in downstream.items():
                for target, sources in self.table_dependencies.items():
                    if tbl in sources and target in downstream:
                        edges.add(f'    "{tbl}" -> "{target}";')
        
        dot_lines.extend(edges)
        dot_lines.append("}")
        
        return "\n".join(dot_lines)
    
    def add_dependency(self, target_table: str, source_tables: List[str], task_name: str = "") -> None:
        """
        手动添加表依赖关系
        
        Args:
            target_table: 目标表名
            source_tables: 源表列表
            task_name: 任务名称
        """
        target = target_table.lower()
        sources = [s.lower() for s in source_tables]
        
        self.table_dependencies[target].update(sources)
        self.all_tables.add(target)
        self.all_tables.update(sources)
        
        if task_name:
            self.table_tasks[target].append(task_name)


def main():
    """主程序入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='数据血缘分析工具')
    parser.add_argument('-p', '--project', default='.', help='项目路径')
    parser.add_argument('-t', '--table', help='目标表名')
    parser.add_argument('-d', '--direction', choices=['upstream', 'downstream', 'both'], 
                        default='upstream', help='分析方向')
    parser.add_argument('-o', '--output', help='输出JSON文件路径')
    parser.add_argument('--dot', help='输出DOT图文件路径')
    parser.add_argument('-i', '--interactive', action='store_true', help='交互式模式')
    
    args = parser.parse_args()
    
    # 初始化分析器
    analyzer = LineageAnalyzer(args.project)
    
    # 扫描项目
    analyzer.scan_project()
    
    if args.interactive or not args.table:
        # 交互式模式
        print("\n" + "="*60)
        print("数据血缘分析工具 - 交互式模式")
        print("="*60)
        
        while True:
            print("\n可用命令:")
            print("  1. 查询上游表")
            print("  2. 查询下游表")
            print("  3. 完整血缘分析")
            print("  4. 导出到JSON")
            print("  5. 生成DOT图")
            print("  6. 手动添加依赖")
            print("  7. 列出所有表")
            print("  0. 退出")
            
            choice = input("\n请选择操作: ").strip()
            
            if choice == '0':
                print("再见!")
                break
            elif choice == '1':
                table = input("请输入目标表名: ").strip()
                if table:
                    analyzer.print_lineage_tree(table, "upstream")
            elif choice == '2':
                table = input("请输入目标表名: ").strip()
                if table:
                    analyzer.print_lineage_tree(table, "downstream")
            elif choice == '3':
                table = input("请输入目标表名: ").strip()
                if table:
                    result = analyzer.analyze_lineage(table)
                    print(json.dumps(result, ensure_ascii=False, indent=2))
            elif choice == '4':
                table = input("请输入目标表名: ").strip()
                output = input("请输入输出文件路径: ").strip()
                if table and output:
                    analyzer.export_to_json(table, output)
            elif choice == '5':
                table = input("请输入目标表名: ").strip()
                output = input("请输入DOT文件路径: ").strip()
                if table and output:
                    dot = analyzer.generate_dot_graph(table, "both")
                    with open(output, 'w', encoding='utf-8') as f:
                        f.write(dot)
                    print(f"DOT图已保存到: {output}")
            elif choice == '6':
                target = input("请输入目标表名: ").strip()
                sources = input("请输入源表名(逗号分隔): ").strip()
                task = input("请输入任务名称: ").strip()
                if target and sources:
                    source_list = [s.strip() for s in sources.split(',')]
                    analyzer.add_dependency(target, source_list, task)
                    print("依赖关系已添加")
            elif choice == '7':
                print("\n所有发现的表:")
                for tbl in sorted(analyzer.all_tables):
                    print(f"  - {tbl}")
            else:
                print("无效的选择")
    else:
        # 命令行模式
        if args.direction == "both":
            analyzer.print_lineage_tree(args.table, "upstream")
            analyzer.print_lineage_tree(args.table, "downstream")
        else:
            analyzer.print_lineage_tree(args.table, args.direction)
            
        if args.output:
            analyzer.export_to_json(args.table, args.output)
            
        if args.dot:
            dot = analyzer.generate_dot_graph(args.table, args.direction)
            with open(args.dot, 'w', encoding='utf-8') as f:
                f.write(dot)
            print(f"DOT图已保存到: {args.dot}")


if __name__ == '__main__':
    main()

#使用方法：py -3 d:\599663\tylaChoi\py-test\lineage_analyzer.py -p D:\Git\bigdata-pms-operator-main -t ads_pms.ads_pms_emp_opt_perf_month -d both