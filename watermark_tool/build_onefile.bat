@echo off
setlocal
chcp 65001 >nul

cd /d "%~dp0.."

echo [1/3] Installing dependencies...
py -m pip install -r ".\watermark_tool\requirements.txt"
if errorlevel 1 (
  echo Failed to install dependencies, check network or Python environment.
  exit /b 1
)

echo [2/3] Building single-file EXE...
py -m PyInstaller --noconfirm --clean --onefile ^
  --name WatermarkTool ^
  --collect-all cv2 ^
  ".\watermark_tool\app.py"
if errorlevel 1 (
  echo Build failed, check logs above.
  exit /b 1
)

echo [3/3] Build completed: .\dist\WatermarkTool.exe
echo You can send WatermarkTool.exe to other Windows machines for direct execution.
