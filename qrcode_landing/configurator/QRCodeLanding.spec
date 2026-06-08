# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec — QRCode 营销网站配置工具
import sys
from pathlib import Path

block_cipher = None

# 模板目录路径
template_dir = Path(__file__).parent.parent / "template"
template_datas = []
if template_dir.exists():
    for f in template_dir.rglob("*"):
        if f.is_file():
            dest_dir = str(f.parent.relative_to(template_dir.parent))
            template_datas.append((str(f), dest_dir))

a = Analysis(
    ['gui.py'],
    pathex=[str(Path(__file__).parent.parent), str(Path(__file__).parent)],
    binaries=[],
    datas=template_datas,
    hiddenimports=['qrcode', 'qrcode.image.pil', 'PIL', 'PIL.Image'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='QRCodeConfigurator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
