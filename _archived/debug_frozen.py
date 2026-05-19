#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""诊断frozen环境下的问题"""

import multiprocessing
import os
import sys

# 设置环境变量
os.environ["STREAMLIT_SERVER_PORT"] = "8501"
os.environ["STREAMLIT_BROWSER_SERVERPORT"] = "8501"
os.environ["STREAMLIT_GLOBAL_DEVELOPMENTMODE"] = "false"
os.environ["STREAMLIT_SERVER_ADDRESS"] = "0.0.0.0"

print(f"[DEBUG] Starting LineageWeb (DEBUG MODE)...")
print(f"[DEBUG] frozen: {getattr(sys, 'frozen', False)}")

if getattr(sys, "frozen", False):
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(sys.executable))
    print(f"[DEBUG] _MEIPASS: {sys._MEIPASS}")
else:
    base_path = os.path.dirname(os.path.abspath(__file__))
    print(f"[DEBUG] _MEIPASS: N/A (not frozen)")

print(f"[DEBUG] base_path: {base_path}")
print(f"[DEBUG] executable: {getattr(sys, 'executable', '')}")

# 添加路径
sys.path.insert(0, base_path)
print(f"[DEBUG] Added base_path to sys.path")

# 检查 tools\lineage 目录
tools_lineage_dir = os.path.join(base_path, "tools", "lineage")
print(f"[DEBUG] Checking tools_lineage_dir: {tools_lineage_dir}")
print(f"[DEBUG] Exists: {os.path.exists(tools_lineage_dir)}")

if os.path.exists(tools_lineage_dir):
    print(f"[DEBUG] Contents: {os.listdir(tools_lineage_dir)}")
    sys.path.insert(0, tools_lineage_dir)
    print(f"[DEBUG] Added tools_lineage_dir to sys.path")

# 检查 .streamlit 目录
streamlit_dir = os.path.join(base_path, ".streamlit")
print(f"[DEBUG] Checking streamlit_dir: {streamlit_dir}")
print(f"[DEBUG] Exists: {os.path.exists(streamlit_dir)}")

# 检查 lineage_web_app.py
app_path = os.path.join(tools_lineage_dir, "lineage_web_app.py")
print(f"[DEBUG] Checking app_path: {app_path}")
print(f"[DEBUG] Exists: {os.path.exists(app_path)}")

print(f"[DEBUG] sys.path: {sys.path[:5]}")

# 尝试导入 lineage_web_app
print("[DEBUG] Attempting to import lineage_web_app...")
try:
    import tools.lineage.lineage_web_app
    print("[DEBUG] Successfully imported lineage_web_app")
except Exception as e:
    print(f"[ERROR] Failed to import lineage_web_app: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

# 尝试导入 streamlit
print("[DEBUG] Attempting to import streamlit...")
try:
    import streamlit
    print(f"[DEBUG] Successfully imported streamlit: {streamlit.__version__}")
except Exception as e:
    print(f"[ERROR] Failed to import streamlit: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

# 尝试导入 streamlit.web.cli
print("[DEBUG] Attempting to import streamlit.web.cli...")
try:
    from streamlit.web.cli import main as st_main
    print("[DEBUG] Successfully imported streamlit.web.cli")
except Exception as e:
    print(f"[ERROR] Failed to import streamlit.web.cli: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

print("[DEBUG] Debug completed")
input("Press Enter to exit...")
