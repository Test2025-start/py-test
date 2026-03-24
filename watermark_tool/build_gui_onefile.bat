@echo off
setlocal
chcp 65001 >nul

cd /d "%~dp0\.."

echo [1/3] 安装依赖...
py -m pip install -r ".\watermark_tool\requirements.txt"
if errorlevel 1 (
  echo 依赖安装失败，请检查网络或 Python 环境。
  exit /b 1
)

echo [2/3] 开始打包 GUI 单文件 EXE...
py -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name WatermarkToolGUI ^
  --collect-all cv2 ^
  ".\watermark_tool\gui.py"
if errorlevel 1 (
  echo 打包失败，请查看上方日志。
  exit /b 1
)

echo [3/3] 打包完成：.\dist\WatermarkToolGUI.exe

