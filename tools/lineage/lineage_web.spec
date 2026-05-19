# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['D:\\599663\\tylaChoi\\py-test\\tools\\lineage\\launcher.py'],
    pathex=['D:\\599663\\tylaChoi\\py-test'],
    binaries=[],
    datas=[
        ('D:\\599663\\tylaChoi\\py-test\\tools\\lineage', 'tools\\lineage'),
        ('D:\\599663\\tylaChoi\\py-test\\tools\\lineage\\.streamlit', '.streamlit'),
    ],
    hiddenimports=[
        'tools',
        'tools.lineage',
        'tools.lineage.lineage_web_app',
        'tools.lineage.lineage_analyzer',
        'streamlit',
        'streamlit.web.cli',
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
    name='LineageWeb',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
