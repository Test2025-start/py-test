#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[1/3] 安装依赖..."
python3 -m pip install -r "./watermark_tool/requirements.txt"

echo "[2/3] 开始打包 macOS GUI 单文件..."
python3 -m PyInstaller --noconfirm --clean --onefile --windowed \
  --name WatermarkToolGUI \
  --collect-all cv2 \
  "./watermark_tool/gui.py"

echo "[3/3] 打包完成: ./dist/WatermarkToolGUI"
echo "可执行文件已生成，双击或命令行运行均可。"

