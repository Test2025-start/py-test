#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ ! -f "./dist/WatermarkToolGUI" ]]; then
  echo "未找到 ./dist/WatermarkToolGUI，请先执行 ./watermark_tool/build_gui_onefile_mac.sh"
  exit 1
fi

if [[ ! -f "./dist/WatermarkTool" ]]; then
  echo "未找到 ./dist/WatermarkTool，请先执行 ./watermark_tool/build_onefile_mac.sh"
  exit 1
fi

PKG_DIR="./release/WatermarkTool_macOS"
PKG_ZIP="./release/WatermarkTool_macOS.zip"

rm -rf "$PKG_DIR"
mkdir -p "$PKG_DIR"

cp "./dist/WatermarkTool" "$PKG_DIR/WatermarkTool"
cp "./dist/WatermarkToolGUI" "$PKG_DIR/WatermarkToolGUI"
cp "./watermark_tool/README.md" "$PKG_DIR/README.md"
chmod +x "$PKG_DIR/WatermarkTool" "$PKG_DIR/WatermarkToolGUI"

rm -f "$PKG_ZIP"
(
  cd "./release"
  zip -r "WatermarkTool_macOS.zip" "WatermarkTool_macOS" >/dev/null
)

echo "发布包已生成: $PKG_ZIP"

