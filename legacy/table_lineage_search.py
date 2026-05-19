#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
表血缘关系搜索工具
具有交互式界面，支持多表名输入、目录指定、输入记忆和联想功能
"""

import os
from tools.lineage.lineage_analyzer import LineageAnalyzer

# 尝试导入readline模块，Windows上可能不可用
try:
    import readline
except ImportError:
    readline = None


class TableLineageSearch:
    """表血缘关系搜索工具"""
    
    def __init__(self):
        """初始化搜索工具"""
        self.analyzer = None
        self.project_path = "."
        self.table_history = []  # 表名历史记录
        self.dir_history = []     # 目录历史记录
        self.all_tables = set()   # 所有发现的表名，用于联想
        
        # 配置readline实现输入联想（仅在readline可用时）
        if readline:
            readline.set_completer(self._completer)
            readline.parse_and_bind('tab: complete')
    
    def _completer(self, text, state):
        """输入联想功能"""
        # 过滤出以text开头的表名
        matches = [table for table in self.all_tables if table.startswith(text)]
        if state < len(matches):
            return matches[state]
        else:
            return None
    
    def _load_history(self):
        """加载历史记录"""
        # 从文件加载历史记录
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
        # 保存历史记录到文件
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
    
    def _scan_project(self):
        """扫描项目"""
        print(f"正在扫描项目目录: {self.project_path}")
        self.analyzer = LineageAnalyzer(self.project_path)
        self.analyzer.scan_project()
        self.all_tables = self.analyzer.all_tables
        print(f"扫描完成，共发现 {len(self.all_tables)} 张表")
    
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
        tasks = self.analyzer.table_tasks.get(table_name, [])
        if tasks:
            print("\n对应任务:")
            for task in tasks:
                print(f"  - {task}")
        else:
            print("\n对应任务: 无")
        
        # 获取所有上游输入
        upstream = self.analyzer.get_upstream_tables(table_name)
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
        self._scan_project()
        
        while True:
            print("\n可用命令:")
            print("  1. 搜索表血缘关系")
            print("  2. 重新扫描目录")
            print("  3. 查看历史记录")
            print("  4. 查看所有表")
            print("  0. 退出")
            
            choice = input("\n请选择操作: ").strip()
            
            if choice == '0':
                print("再见!")
                break
            elif choice == '1':
                # 搜索表血缘关系
                tables_input = input("请输入表名(多个表名用逗号分隔): ").strip()
                if tables_input:
                    table_names = [t.strip() for t in tables_input.split(',')]
                    for table_name in table_names:
                        if table_name:
                            self._search_table(table_name)
            elif choice == '2':
                # 重新扫描目录
                dir_input = input("请输入目录路径(回车表示当前目录): ").strip()
                if dir_input:
                    if os.path.exists(dir_input):
                        self.project_path = dir_input
                        self.dir_history.append(dir_input)
                        self._scan_project()
                    else:
                        print(f"目录不存在: {dir_input}")
                else:
                    self.project_path = "."
                    self._scan_project()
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
    search_tool = TableLineageSearch()
    search_tool.run()
