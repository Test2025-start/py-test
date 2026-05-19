#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""简化的诊断脚本"""

import sys
import os

print("[SIMPLE TEST] Starting...")
print(f"[SIMPLE TEST] frozen: {getattr(sys, 'frozen', False)}")

if getattr(sys, 'frozen', False):
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(sys.executable))
    print(f"[SIMPLE TEST] _MEIPASS: {sys._MEIPASS}")
else:
    base_path = os.path.dirname(os.path.abspath(__file__))
    print(f"[SIMPLE TEST] _MEIPASS: N/A")

print(f"[SIMPLE TEST] base_path: {base_path}")

# 添加路径
sys.path.insert(0, base_path)
tools_lineage_path = os.path.join(base_path, 'tools', 'lineage')
if os.path.isdir(tools_lineage_path):
    sys.path.insert(0, tools_lineage_path)
    print(f"[SIMPLE TEST] Added tools_lineage_path to sys.path")

# 检查文件
app_path = os.path.join(tools_lineage_path, 'lineage_web_app.py')
print(f"[SIMPLE TEST] Checking app_path: {app_path}")
print(f"[SIMPLE TEST] Exists: {os.path.exists(app_path)}")

print("[SIMPLE TEST] Attempting to import...")
try:
    import tools.lineage.lineage_web_app
    print("[SIMPLE TEST] Successfully imported lineage_web_app")
except Exception as e:
    print(f"[SIMPLE TEST] ERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print("[SIMPLE TEST] All done!")
