# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files
from PyInstaller.utils.hooks import collect_submodules
from PyInstaller.utils.hooks import copy_metadata

datas = [('d:\\599663\\tylaChoi\\py-test\\tools\\lineage', 'tools/lineage')]
hiddenimports = ['streamlit', 'streamlit.web.cli', 'streamlit.web.bootstrap', 'streamlit.components.v1', 'tools.lineage', 'tools.lineage.lineage_web_app', 'tools.lineage.lineage_analyzer', 'tools.lineage.job_dependency_analyzer']
datas += collect_data_files('streamlit')
datas += collect_data_files('tornado')
datas += copy_metadata('streamlit')
hiddenimports += collect_submodules('streamlit')


a = Analysis(
    ['d:\\599663\\tylaChoi\\py-test\\tools\\lineage\\app_main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['d:\\599663\\tylaChoi\\py-test\\tools\\lineage\\runtime_hook.py'],
    excludes=['tkinter', 'matplotlib', 'numpy', 'pandas', 'scipy', 'PIL', 'pyspark', 'pyarrow', 'findspark'],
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
    console=False,
    disable_windowed_traceback=True,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
