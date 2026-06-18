# -*- coding: utf-8 -*-
"""
build.py — ImageToExcel 打包脚本
统一输出路径: image_to_excel/dist/
自动备份旧版到:   image_to_excel/backup/（保留最新5个）
用法: python build.py
"""
import os
import shutil
import subprocess
import sys
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(SCRIPT_DIR, "dist")
BACKUP_DIR = os.path.join(SCRIPT_DIR, "backup")
SPEC_FILE = os.path.join(SCRIPT_DIR, "ImageToExcel.spec")
EXE_NAME = "ImageToExcel.exe"
EXE_PATH = os.path.join(DIST_DIR, EXE_NAME)


def backup_old():
    """备份旧版本"""
    if not os.path.isfile(EXE_PATH):
        print(f"[备份] 无需备份，{EXE_PATH} 不存在")
        return

    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"ImageToExcel_{ts}.exe"
    backup_path = os.path.join(BACKUP_DIR, backup_name)
    shutil.copy2(EXE_PATH, backup_path)
    size_mb = os.path.getsize(backup_path) / (1024 * 1024)
    print(f"[备份] 已保存 -> backup/{backup_name} ({size_mb:.1f} MB)")

    # 清理：只保留最新5个备份
    backups = sorted(
        [f for f in os.listdir(BACKUP_DIR)
         if f.startswith("ImageToExcel_") and f.endswith(".exe")]
    )
    for old in backups[:-5]:
        os.remove(os.path.join(BACKUP_DIR, old))
        print(f"[清理] 删除旧备份: {old}")


def build():
    """执行 PyInstaller 打包"""
    cmd = [
        sys.executable, "-m", "PyInstaller",
        SPEC_FILE,
        "--noconfirm",
        "--clean",
        "--distpath", DIST_DIR,
        "--workpath", os.path.join(os.path.dirname(SCRIPT_DIR), "build", "ImageToExcel"),
    ]
    print(f"\n[打包] 执行: {' '.join(cmd)}\n")
    result = subprocess.run(cmd, capture_output=False)
    if result.returncode != 0:
        print(f"\n[错误] 打包失败! 返回码: {result.returncode}")
        sys.exit(1)

    if os.path.isfile(EXE_PATH):
        size_mb = os.path.getsize(EXE_PATH) / (1024 * 1024)
        print(f"\n[完成] {DIST_DIR}\\{EXE_NAME} ({size_mb:.1f} MB)")
    else:
        print(f"\n[警告] 打包完成但未找到输出文件: {EXE_PATH}")


if __name__ == "__main__":
    print("=" * 50)
    print("  ImageToExcel Build & Backup")
    print("=" * 50)

    # 先备份再打包
    backup_old()
    build()
