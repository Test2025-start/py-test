@echo off
setlocal
chcp 65001 >nul

set PYTHON=py -3

echo ============================================
echo   ImageToExcel — 图片批量导入Excel工具
echo   打包脚本 (单文件 exe)
echo ============================================
echo.

echo [1/2] 安装依赖...
%PYTHON% -m pip install pyinstaller openpyxl Pillow --quiet
if errorlevel 1 (
    echo 依赖安装失败！
    pause
    exit /b 1
)

echo [2/2] 打包可执行文件...
%PYTHON% -m PyInstaller --clean --noconfirm ImageToExcel.spec
if errorlevel 1 (
    echo 打包失败！
    pause
    exit /b 1
)

echo.
echo ============================================
echo   打包完成！
echo   输出文件: dist\ImageToExcel.exe
echo ============================================
pause
