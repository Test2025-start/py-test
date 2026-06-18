# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for ImageToExcel — 图片批量导入Excel工具
打包为单文件窗口化 exe（GUI 模式）
输出目录和备份逻辑由 build.py 统一管理
"""
import os

SPEC_DIR = os.path.dirname(os.path.abspath(SPEC))
REPO_ROOT = os.path.abspath(os.path.join(SPEC_DIR, ".."))

a = Analysis(
    [os.path.join(SPEC_DIR, "gui.py")],
    pathex=[REPO_ROOT, SPEC_DIR],
    binaries=[],
    datas=[],
    hiddenimports=[
        "xlsxwriter",
        "PIL",
        "PIL.Image",
        "reportlab",
        "reportlab.lib.pagesizes",
        "reportlab.lib.units",
        "reportlab.pdfgen.canvas",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="ImageToExcel",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
