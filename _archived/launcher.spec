# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:\\599663\\tylaChoi\\py-test\\tools\\lineage\\launcher.py'],
    pathex=[],
    binaries=[],
    datas=[('D:\\599663\\tylaChoi\\py-test\\tools\\lineage', 'tools/lineage'), ('D:\\599663\\tylaChoi\\py-test\\tools\\lineage\\.streamlit', '.streamlit')],
    hiddenimports=[],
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
    [],
    exclude_binaries=True,
    name='launcher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='launcher',
)
