#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
血缘分析工具 - 独立打包入口（PyInstaller onefile）

最终方案：
1. --windowed 实现真正的无黑窗口启动
2. 禁止 Streamlit 自动打开浏览器（headless=True），只由我们打开一次
3. 不启用 enableStaticServing，保持 Streamlit 默认架构
   （前端由 Tornado StaticFileHandler catch-all 服务 streamlit/static/）
"""

import multiprocessing
import os
import sys
import threading
import time
import webbrowser

# ── 日志系统 ──────────────────────────────────────────────────────
LOG_FILE = os.path.join(os.path.expanduser("~"), "lineage_debug.log")
APP_PORT = 8501

# 最早期的日志（不依赖任何复杂函数）
try:
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"=== APP START {time.strftime('%H:%M:%S')} ===\n")
except Exception:
    pass


def _log(msg):
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    try:
        print(line, flush=True)
    except Exception:
        pass
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def _log_exc():
    import traceback as tb
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            tb.print_exc(file=f)
    except Exception:
        pass


_log("=" * 50)
_log(f"  血缘分析工具 (port={APP_PORT})")
_log("=" * 50)


def setup_environment():
    """设置环境变量——在 import streamlit 之前完成"""
    os.environ["STREAMLIT_SERVER_PORT"] = str(APP_PORT)
    os.environ["STREAMLIT_BROWSER_SERVERPORT"] = str(APP_PORT)
    os.environ["STREAMLIT_GLOBAL_DEVELOPMENTMODE"] = "false"
    os.environ["STREAMLIT_SERVER_ADDRESS"] = "0.0.0.0"
    # ★ 关键：禁止 Streamlit 自动打开浏览器
    os.environ["STREAMLIT_SERVER_HEADLESS"] = "true"
    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"


def open_browser_once(url: str, delay: float = 3.5):
    """延迟打开浏览器——全局只调用一次"""
    time.sleep(delay)
    try:
        webbrowser.open(url)
        _log(f"[BROWSER] Opened: {url}")
    except Exception as e:
        _log(f"[BROWSER] Error: {e}")


def main():
    try:
        _do_main()
    except SystemExit:
        raise
    except KeyboardInterrupt:
        _log("[INFO] Ctrl+C")
    except Exception as e:
        _log(f"[FATAL] {type(e).__name__}: {e}")
        _log_exc()
        time.sleep(3)


def _do_main():
    multiprocessing.freeze_support()
    setup_environment()

    frozen = getattr(sys, "frozen", False)
    meipass = getattr(sys, "_MEIPASS", None)

    # sys.path 设置
    if frozen and meipass:
        if meipass not in sys.path:
            sys.path.insert(0, meipass)
        for p in [os.path.join(meipass, "tools"),
                  os.path.join(meipass, "tools", "lineage")]:
            if os.path.isdir(p) and p not in sys.path:
                sys.path.insert(0, p)
    else:
        here = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(here))
        if project_root not in sys.path:
            sys.path.insert(0, project_root)
        if here not in sys.path:
            sys.path.insert(0, here)

    _log(f"frozen={frozen}, _MEIPASS={meipass}")

    # 目标脚本
    if frozen and meipass:
        target_script = os.path.join(meipass, "tools", "lineage", "lineage_web_app.py")
        if not os.path.exists(target_script):
            target_script = os.path.join(meipass, "lineage_web_app.py")
    else:
        target_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lineage_web_app.py")

    _log(f"Target: {target_script}")
    _log(f"Exists: {os.path.exists(target_script)}")

    if not os.path.exists(target_script):
        _log("[ERROR] Target script not found!")
        time.sleep(3)
        sys.exit(1)

    # ═══════════════════════════════════════════════════════════════
    # Patch 阶段：在 import streamlit 之后、bootstrap.run() 之前
    # ═══════════════════════════════════════════════════════════════
    import streamlit.web.bootstrap as bootstrap
    from streamlit.web.server import server_util
    from streamlit import config as st_config
    from streamlit import cli_util

    # ── Patch A: 强制 developmentMode=False ────────────────────
    # bootstrap.run() 内部会根据脚本路径判断是否设为 True
    _orig_get_option = st_config.get_option

    def _patched_get_option(option_name, *args, **kwargs):
        val = _orig_get_option(option_name, *args, **kwargs)
        if option_name == "global.developmentMode" and val is True:
            return False
        return val

    st_config.get_option = _patched_get_option
    _log("[PATCH-A] config.get_option patched (devMode forced False)")

    # ── Patch B: 强制浏览器端口为 APP_PORT ─────────────────────
    # 避免 Streamlit 显示 localhost:3000 并尝试打开它
    _orig_get_port = server_util._get_browser_address_bar_port

    def _patched_get_port():
        return APP_PORT

    server_util._get_browser_address_bar_port = _patched_get_port
    _log(f"[PATCH-B] browser port forced to {APP_PORT}")

    # ── Patch C: 拦截 cli_util.open_browser ────────────────────
    # 这才是 Streamlit 内部实际调用的打开浏览器的函数！
    _orig_cli_open = cli_util.open_browser

    def _patched_cli_open(url):
        s = str(url)
        if f":{APP_PORT}" in s or f":{APP_PORT}/" in s:
            _log(f"[CLI_OPEN] Allowing: {s[:60]}")
            return _orig_cli_open(url)
        _log(f"[CLI_OPEN] BLOCKED: {s[:60]}")

    cli_util.open_browser = _patched_cli_open
    _log("[PATCH-C] cli_util.open_browser intercepted")

    # ── Patch D: 也拦截 webbrowser.open（双重保险） ────────────
    _orig_wb_open = webbrowser.open
    _browser_opened = False
    _open_lock = threading.Lock()

    def _safe_open(url, new=0, autoraise=True):
        s = str(url)
        with _open_lock:
            nonlocal _browser_opened
            if f":{APP_PORT}" in s:
                if not _browser_opened:
                    _browser_opened = True
                    _log(f"[WB_OPEN] Opening: {s[:60]}")
                    return _orig_wb_open(url, new=new, autoraise=autoraise)
                else:
                    _log(f"[WB_OPEN] DUPLICATE blocked: {s[:60]}")
                    return True
            else:
                _log(f"[WB_OPEN] NON-TARGET blocked: {s[:60]}")
                return True

    webbrowser.open = _safe_open
    _log("[PATCH-D] webbrowser.open intercepted (dedup)")

    # 启动浏览器线程（唯一合法的打开操作）
    url = f"http://localhost:{APP_PORT}"
    threading.Thread(target=open_browser_once, args=(url,), daemon=True).start()
    _log(f"Scheduled browser open: {url}")

    # ── 调用 bootstrap.run() ───────────────────────────────────
    sys.argv = [
        "streamlit", "run", target_script,
        f"--server.port={APP_PORT}",
        "--server.address=0.0.0.0",
        "--global.developmentMode=false",
        "--server.headless=true",
    ]

    _log("=" * 50)
    _log("Calling bootstrap.run...")
    try:
        bootstrap.run(
            main_script_path=target_script,
            is_hello=False,
            args=sys.argv[2:],
            flag_options={
                "server.port": APP_PORT,
                "server.address": "0.0.0.0",
                "global.developmentMode": False,
                "server.headless": True,
                "browser.gatherUsageStats": False,
                "browser.serverAddress": "localhost",
                "browser.serverPort": APP_PORT,
            },
        )
        _log("[INFO] bootstrap.run returned (server stopped)")
    except SystemExit:
        raise
    except Exception as e:
        _log(f"[FATAL] bootstrap.run: {type(e).__name__}: {e}")
        _log_exc()
        time.sleep(3)


if __name__ == "__main__":
    main()
