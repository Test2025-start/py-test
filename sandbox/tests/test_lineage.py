#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试血缘分析器的基本功能
"""

import os
from tools.lineage.lineage_analyzer import LineageAnalyzer

print("测试LineageAnalyzer...")

try:
    # 测试初始化
    analyzer = LineageAnalyzer(".")
    print("初始化成功")
    
    # 测试扫描项目
    analyzer.scan_project()
    print(f"扫描完成，发现 {len(analyzer.all_tables)} 张表")
    
    # 测试获取所有表
    print("所有发现的表:")
    for table in sorted(analyzer.all_tables):
        print(f"  - {table}")
        
    print("测试完成")
except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()
