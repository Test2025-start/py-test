#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "[1/3] 安装依赖..."
python3 -m pip install -r "./watermark_tool/requirements.txt"

echo "[2/3] 开始打包 macOS 单文件..."
python3 -m PyInstaller --noconfirm --clean --onefile \
  --name WatermarkTool \
  --collect-all cv2 \
  "./watermark_tool/app.py"

echo "[3/3] 打包完成: ./dist/WatermarkTool"
echo "可将该可执行文件分发到同架构的 macOS 终端使用。"

