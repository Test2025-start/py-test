#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Dev / PyInstaller entry: put bundle root on sys.path and run Streamlit on lineage_web_app."""

from __future__ import annotations

import multiprocessing
import os
import sys

# 确保所有需要的模块都被导入，这样 PyInstaller 就能收集到它们
import tools.lineage
import tools.lineage.lineage_web_app
import tools.lineage.lineage_analyzer


def _bundle_root() -> str:
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass and os.path.isdir(meipass):
            return meipass
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        return exe_dir
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(here, "..", ".."))


def main() -> None:
    multiprocessing.freeze_support()
    os.environ["STREAMLIT_SERVER_PORT"] = "8501"
    os.environ["STREAMLIT_BROWSER_SERVERPORT"] = "8501"
    os.environ["STREAMLIT_GLOBAL_DEVELOPMENTMODE"] = "false"
    os.environ["STREAMLIT_SERVER_ADDRESS"] = "0.0.0.0"
    
    root = _bundle_root()
    print(f"[DEBUG] bundle_root: {root}")
    print(f"[DEBUG] frozen: {getattr(sys, 'frozen', False)}")
    print(f"[DEBUG] executable: {getattr(sys, 'executable', '')}")
    print(f"[DEBUG] _MEIPASS: {getattr(sys, '_MEIPASS', None)}")
    print(f"[DEBUG] Current working directory: {os.getcwd()}")
    
    if root not in sys.path:
        sys.path.insert(0, root)
    
    # 确保 tools/lineage 也在 sys.path 中
    tools_lineage_dir = os.path.join(root, "tools", "lineage")
    if tools_lineage_dir not in sys.path:
        sys.path.insert(0, tools_lineage_dir)
    
    print(f"[DEBUG] sys.path: {sys.path[:10]}")
    
    # 直接运行 lineage_web_app
    try:
        # 获取应用脚本的位置
        app_path = None
        
        # 检查多个位置
        if getattr(sys, "frozen", False):
            # 打包环境
            check_paths = [
                os.path.join(tools_lineage_dir, "lineage_web_app.py"),
                os.path.join(root, "lineage_web_app.py"),
            ]
            for p in check_paths:
                print(f"[DEBUG] Checking path: {p}")
                if os.path.exists(p):
                    app_path = p
                    break
        else:
            # 开发环境
            app_path = os.path.join(tools_lineage_dir, "lineage_web_app.py")
        
        if app_path is None or not os.path.exists(app_path):
            raise Exception(f"Could not find lineage_web_app.py, checked: {check_paths}")
        
        print(f"[DEBUG] Found app script at: {app_path}")
        
        # 准备参数
        extra = list(sys.argv[1:])
        if "--server.port" not in " ".join(extra):
            extra.insert(0, "--server.port=8501")
        
        sys.argv = ["streamlit", "run", app_path, *extra]
        
        print(f"[DEBUG] Running streamlit with: {sys.argv}")
        
        # 运行 Streamlit
        from streamlit.web.cli import main as st_main
        print("[DEBUG] Successfully imported streamlit.web.cli")
        st_main()
        
    except Exception as e:
        sys.stderr.write(f"[ERROR] Failed to run streamlit: {type(e).__name__}: {e}\n")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)


if __name__ == "__main__":
    main()
