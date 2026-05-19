@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0..\.."

echo ====================================
echo  构建 LineageWeb.exe
echo ====================================
echo.

:: 检查 Python
where py >nul 2>&1
if %ERRORLEVEL% equ 0 (
    set PYTHON_CMD=py
    goto :build
)

where python >nul 2>&1
if %ERRORLEVEL% equ 0 (
    set PYTHON_CMD=python
    goto :build
)

echo [ERROR] 未找到 Python，请先安装 Python 3.10+
pause
exit /b 1

:build
%PYTHON_CMD% tools\lineage\build.py
if %ERRORLEVEL% equ 0 (
    echo.
    echo ====================================
    echo  构建完成！输出: dist\LineageWeb.exe
    echo ====================================
) else (
    echo.
    echo [ERROR] 构建失败
)
pause
