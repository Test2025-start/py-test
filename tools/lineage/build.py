#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
构建 LineageWeb.exe 的脚本

将血缘分析工具打包为单个 exe 文件（--onefile），
接收者无需安装 Python 或任何依赖，双击即可使用。

用法:
    python build.py
    或
    py build.py
"""

import os
import shutil
import subprocess
import sys

# ── 路径配置 ──────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))  # .../py-test (从 tools/lineage 向上两级)
LINEAGE_DIR = SCRIPT_DIR  # tools/lineage
EXE_NAME = "LineageWeb"
APP_MAIN = os.path.join(LINEAGE_DIR, "app_main.py")
STREAMLIT_CONFIG = os.path.join(LINEAGE_DIR, ".streamlit")
RUNTIME_HOOK = os.path.join(LINEAGE_DIR, "runtime_hook.py")


def clean_build():
    """清理旧的构建产物"""
    build_dir = os.path.join(PROJECT_ROOT, "build", EXE_NAME)
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
        print(f"[CLEAN] 已删除: {build_dir}")


def build():
    """执行 PyInstaller 构建"""
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--onefile",
        "--windowed",
        "--disable-windowed-traceback",
        "--name", EXE_NAME,
        # ★ 直接打包到项目根目录 dist\，构建临时文件放 build\
        f"--distpath={os.path.join(PROJECT_ROOT, 'dist')}",
        f"--workpath={os.path.join(PROJECT_ROOT, 'build')}",
        # 数据文件
        f"--add-data={LINEAGE_DIR}{os.pathsep}tools/lineage",
        # 隐藏导入
        "--hidden-import=streamlit",
        "--hidden-import=streamlit.web.cli",
        "--hidden-import=streamlit.web.bootstrap",
        "--hidden-import=streamlit.components.v1",
        "--hidden-import=tools.lineage",
        "--hidden-import=tools.lineage.lineage_web_app",
        "--hidden-import=tools.lineage.lineage_analyzer",
        "--hidden-import=tools.lineage.job_dependency_analyzer",
        # ★ 收集所有 streamlit 子模块（避免 ModuleNotFoundError）
        "--collect-submodules=streamlit",
        # ★ 问题3优化：精确收集 Streamlit 的元数据文件（而非 --collect-all 全量收集）
        # 只收集 dist-info/METADATA 等包元数据，避免收集大量无用的 .dist-info 文件
        "--copy-metadata=streamlit",
        # 收集 streamlit 的数据文件（静态资源、配置模板等，这些是必须的）
        "--collect-data=streamlit",
        "--collect-data=tornado",
        # 排除不需要的大型模块以减小体积和启动时间
        "--exclude-module=tkinter",
        "--exclude-module=matplotlib",
        "--exclude-module=numpy",
        "--exclude-module=pandas",
        "--exclude-module=scipy",
        "--exclude-module=PIL",
        # 排除 PySpark 相关（极大加速构建）
        "--exclude-module=pyspark",
        "--exclude-module=pyarrow",
        "--exclude-module=findspark",
        # 运行时钩子
        f"--runtime-hook={RUNTIME_HOOK}",
        # 入口文件
        APP_MAIN,
    ]

    print("=" * 60)
    print("  开始构建 LineageWeb.exe (windowed, optimized)")
    print("=" * 60)
    print(f"入口: {APP_MAIN}")
    print(f"输出: {os.path.join(PROJECT_ROOT, 'dist', EXE_NAME + '.exe')}")
    print("-" * 60)

    result = subprocess.run(cmd, cwd=PROJECT_ROOT)

    if result.returncode != 0:
        print("\n[ERROR] 构建失败!")
        return False

    exe_path = os.path.join(PROJECT_ROOT, "dist", f"{EXE_NAME}.exe")
    if os.path.exists(exe_path):
        size_mb = os.path.getsize(exe_path) / (1024 * 1024)
        print(f"\n[OK] 构建成功!")
        print(f"     文件: {exe_path}")
        print(f"     大小: {size_mb:.1f} MB")
    else:
        print("\n[WARNING] 构建完成但未找到输出文件")

    return True


if __name__ == "__main__":
    clean_build()
    success = build()
    sys.exit(0 if success else 1)
