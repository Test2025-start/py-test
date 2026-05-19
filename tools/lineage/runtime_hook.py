#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PyInstaller 运行时钩子

在 exe 启动时自动将 _MEIPASS 中的 tools/lineage 目录
添加到 sys.path，确保 lineage_web_app.py 内的
'from tools.lineage.lineage_analyzer import' 能正确解析。
"""

import os
import sys


def _setup_path():
    if not getattr(sys, "frozen", False):
        return

    meipass = getattr(sys, "_MEIPASS", None)
    if not meipass or not os.path.isdir(meipass):
        return

    # 将 _MEIPASS 本身和 tools/lineage 都加入 sys.path
    # 因为 lineage_web_app.py 在 _MEIPASS 根目录下（作为数据文件复制）
    # 而 'from tools.lineage.xxx import' 需要 tools 包可被发现
    if meipass not in sys.path:
        sys.path.insert(0, meipass)

    lineage_dir = os.path.join(meipass, "tools", "lineage")
    if os.path.isdir(lineage_dir) and lineage_dir not in sys.path:
        sys.path.insert(0, lineage_dir)


_setup_path()
