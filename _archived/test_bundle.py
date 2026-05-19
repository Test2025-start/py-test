#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试打包后的数据文件访问"""

import sys
import os

print(f"[TEST] frozen: {getattr(sys, 'frozen', False)}")
print(f"[TEST] _MEIPASS: {getattr(sys, '_MEIPASS', None)}")
print(f"[TEST] executable: {getattr(sys, 'executable', '')}")

if getattr(sys, 'frozen', False):
    # 在打包环境中，检查数据文件是否存在
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(sys.executable))

    print(f"[TEST] base_path: {base_path}")

    # 检查 tools\lineage 目录
    tools_lineage_path = os.path.join(base_path, 'tools', 'lineage')
    print(f"[TEST] Checking: {tools_lineage_path}")
    print(f"[TEST] Exists: {os.path.exists(tools_lineage_path)}")

    if os.path.exists(tools_lineage_path):
        print(f"[TEST] Contents: {os.listdir(tools_lineage_path)}")

    # 检查 .streamlit 目录
    streamlit_path = os.path.join(base_path, '.streamlit')
    print(f"[TEST] Checking: {streamlit_path}")
    print(f"[TEST] Exists: {os.path.exists(streamlit_path)}")

    if os.path.exists(streamlit_path):
        print(f"[TEST] Contents: {os.listdir(streamlit_path)}")

print("[TEST] Test completed")
input("Press Enter to exit...")
