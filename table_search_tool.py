#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
表血缘关系搜索工具
具有交互式界面，支持多表名输入、目录指定、输入记忆和联想功能
"""

import os
import re
from collections import defaultdict

class TableSearchTool:
    """表血缘关系搜索工具"""
    
    def __init__(self):
        """初始化搜索工具"""
        self.project_path = "."
        self.table_history = []  # 表名历史记录
        self.dir_history = []     # 目录历史记录
        self.all_tables = set()   # 所有发现的表名
        self.table_tasks = defaultdict(list)  # 表对应的任务
        self.table_dependencies = defaultdict(set)  # 表依赖关系
    
    def _scan_files(self, directory):
        """扫描目录中的SQL文件和配置文件"""
        print(f"正在扫描目录: {directory}")
        
        for root, dirs, files in os.walk(directory):
            # 跳过隐藏目录和构建输出目录
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('target', 'node_modules', '__pycache__')]
            
            for file in files:
                file_lower = file.lower()
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, self.project_path)
                
                if file_lower.endswith('.sql') or file_lower.endswith('.hql'):
                    self._parse_sql_file(file_path, rel_path)
                elif file_lower.endswith('.json') and 'lineage' in file_lower:
                    self._parse_json_file(file_path)
        
        print(f"扫描完成，共发现 {len(self.all_tables)} 张表")
    
    def _parse_sql_file(self, file_path, task_name):
        """解析SQL文件，提取表依赖关系"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='gbk') as f:
                    content = f.read()
            except Exception:
                return
        except Exception:
            return
        
        # 移除注释
        content = re.sub(r'--.*$', '', content, flags=re.MULTILINE)
        content = re.sub(r'/*.*?*/', '', content, flags=re.DOTALL)
        
        # 解析目标表
        target_patterns = [
            r'INSERT\s+(?:INTO\s+|OVERWRITE\s+(?:TABLE\s+)?)?(\w+(?:\.\w+)*)',
            r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+(?:\.\w+)*)\s+AS'
        ]
        
        target_tables = []
        for pattern in target_patterns:
            for match in re.finditer(pattern, content, re.IGNORECASE):
                target_tables.append(match.group(1).lower())
        
        # 解析源表
        source_patterns = [
            r'FROM\s+(\w+(?:\.\w+)*)',
            r'JOIN\s+(\w+(?:\.\w+)*)'
        ]
        
        source_tables = set()
        for pattern in source_patterns:
            for match in re.finditer(pattern, content, re.IGNORECASE):
                table = match.group(1).lower()
                if table not in ['select', 'dual', 'values']:
                    source_tables.add(table)
        
        # 建立依赖关系
        for target in target_tables:
            sources = source_tables - {target}
            if sources:
                self.table_dependencies[target].update(sources)
                self.table_tasks[target].append(task_name)
                self.all_tables.add(target)
                self.all_tables.update(sources)
    
    def _parse_json_file(self, file_path):
        """解析JSON配置文件"""
        try:
            import json
            with open(file_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            for task in config.get('tasks', []):
                target = task.get('target_table', '').lower()
                sources = [s.lower() for s in task.get('source_tables', [])]
                task_name = task.get('name', file_path)
                
                if target and sources:
                    self.table_dependencies[target].update(sources)
                    self.table_tasks[target].append(task_name)
                    self.all_tables.add(target)
                    self.all_tables.update(sources)
        except Exception:
            pass
    
    def _get_upstream_tables(self, table_name):
        """获取表的所有上游表"""
        table_name = table_name.lower()
        result = {}
        visited = {table_name}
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
                        "tasks": tasks
                    }
                    queue.append((upstream_table, level + 1))
        
        return result
    
    def _load_history(self):
        """加载历史记录"""
        history_file = os.path.join(os.path.expanduser("~"), ".table_search_history")
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            self.table_history.append(line)
            except Exception:
                pass
    
    def _save_history(self):
        """保存历史记录"""
        history_file = os.path.join(os.path.expanduser("~"), ".table_search_history")
        try:
            # 去重并保持最近使用的顺序
            unique_history = []
            seen = set()
            for table in reversed(self.table_history):
                if table not in seen:
                    seen.add(table)
                    unique_history.insert(0, table)
            
            # 只保存最近100条
            with open(history_file, 'w', encoding='utf-8') as f:
                for table in unique_history[:100]:
                    f.write(table + '\n')
        except Exception:
            pass
    
    def _search_table(self, table_name):
        """搜索表的血缘关系"""
        table_name = table_name.lower()
        
        # 添加到历史记录
        if table_name not in self.table_history:
            self.table_history.append(table_name)
            self._save_history()
        
        print(f"\n{'='*60}")
        print(f"表 [{table_name}] 的血缘分析结果")
        print(f"{'='*60}")
        
        # 获取表对应的任务
        tasks = self.table_tasks.get(table_name, [])
        if tasks:
            print("\n对应任务:")
            for task in tasks:
                print(f"  - {task}")
        else:
            print("\n对应任务: 无")
        
        # 获取所有上游输入
        upstream = self._get_upstream_tables(table_name)
        if upstream:
            print("\n上游输入表:")
            # 按层级分组
            by_level = {}
            for tbl, info in upstream.items():
                level = info["level"]
                if level not in by_level:
                    by_level[level] = []
                by_level[level].append((tbl, info))
            
            # 打印上游表
            for level in sorted(by_level.keys()):
                print(f"  第 {level} 层:")
                for tbl, info in by_level[level]:
                    tasks_str = ", ".join(info["tasks"]) if info["tasks"] else "无对应任务"
                    print(f"    - {tbl} (任务: {tasks_str})")
            print(f"\n共 {len(upstream)} 张上游表")
        else:
            print("\n上游输入表: 无")
    
    def run(self):
        """运行交互式界面"""
        print("表血缘关系搜索工具")
        print("="*60)
        
        # 加载历史记录
        self._load_history()
        
        # 初始扫描
        self._scan_files(self.project_path)
        
        while True:
            print("\n可用命令:")
            print("  1. 搜索表血缘关系")
            print("  2. 重新扫描目录")
            print("  3. 查看历史记录")
            print("  4. 查看所有表")
            print("  0. 退出")
            
            try:
                choice = input("\n请选择操作: ").strip()
            except EOFError:
                break
            
            if choice == '0':
                print("再见!")
                break
            elif choice == '1':
                # 搜索表血缘关系
                try:
                    tables_input = input("请输入表名(多个表名用逗号分隔): ").strip()
                except EOFError:
                    continue
                
                if tables_input:
                    table_names = [t.strip() for t in tables_input.split(',')]
                    for table_name in table_names:
                        if table_name:
                            self._search_table(table_name)
            elif choice == '2':
                # 重新扫描目录
                try:
                    dir_input = input("请输入目录路径(回车表示当前目录): ").strip()
                except EOFError:
                    continue
                
                if dir_input:
                    if os.path.exists(dir_input):
                        self.project_path = dir_input
                        self.dir_history.append(dir_input)
                        # 重置数据
                        self.all_tables = set()
                        self.table_tasks = defaultdict(list)
                        self.table_dependencies = defaultdict(set)
                        self._scan_files(self.project_path)
                    else:
                        print(f"目录不存在: {dir_input}")
                else:
                    self.project_path = "."
                    # 重置数据
                    self.all_tables = set()
                    self.table_tasks = defaultdict(list)
                    self.table_dependencies = defaultdict(set)
                    self._scan_files(self.project_path)
            elif choice == '3':
                # 查看历史记录
                print("\n表名历史记录:")
                if self.table_history:
                    for i, table in enumerate(self.table_history[-10:], 1):  # 只显示最近10条
                        print(f"  {i}. {table}")
                else:
                    print("  无历史记录")
                
                print("\n目录历史记录:")
                if self.dir_history:
                    for i, directory in enumerate(self.dir_history[-5:], 1):  # 只显示最近5条
                        print(f"  {i}. {directory}")
                else:
                    print("  无历史记录")
            elif choice == '4':
                # 查看所有表
                print("\n所有发现的表:")
                if self.all_tables:
                    for i, table in enumerate(sorted(self.all_tables), 1):
                        print(f"  {i}. {table}")
                else:
                    print("  无表")
            else:
                print("无效的选择")


if __name__ == '__main__':
    try:
        search_tool = TableSearchTool()
        search_tool.run()
    except Exception as e:
        print(f"程序运行出错: {e}")
        import traceback
        traceback.print_exc()
