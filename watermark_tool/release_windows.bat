@echo off
setlocal
chcp 65001 >nul

cd /d "%~dp0\.."

if not exist ".\dist\WatermarkToolGUI.exe" (
  echo 未找到 .\dist\WatermarkToolGUI.exe，请先执行 .\watermark_tool\build_gui_onefile.bat
  exit /b 1
)

if not exist ".\dist\WatermarkTool.exe" (
  echo 未找到 .\dist\WatermarkTool.exe，请先执行 .\watermark_tool\build_onefile.bat
  exit /b 1
)

set "PKG_DIR=.\release\WatermarkTool_Windows"
set "PKG_ZIP=.\release\WatermarkTool_Windows.zip"

if exist "%PKG_DIR%" rmdir /s /q "%PKG_DIR%"
mkdir "%PKG_DIR%"

copy /y ".\dist\WatermarkTool.exe" "%PKG_DIR%\WatermarkTool.exe" >nul
copy /y ".\dist\WatermarkToolGUI.exe" "%PKG_DIR%\WatermarkToolGUI.exe" >nul
copy /y ".\watermark_tool\README.md" "%PKG_DIR%\README.md" >nul

powershell -NoProfile -Command "Compress-Archive -Path '%PKG_DIR%\*' -DestinationPath '%PKG_ZIP%' -Force"
if errorlevel 1 (
  echo 打包发布 zip 失败。
  exit /b 1
)

echo 发布包已生成: %PKG_ZIP%

