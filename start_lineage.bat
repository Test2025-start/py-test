@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

:: ── LineageWeb 血缘分析工具 启动器 ──
:: 双击此文件即可启动血缘分析 Web 应用

set "EXE_FILE=%~dp0dist\LineageWeb.exe"

if exist "%EXE_FILE%" (
    start "" "%EXE_FILE%"
) else (
    echo.
    echo  ╔══════════════════════════════════════╗
    echo  ║   LineageWeb.exe 不存在，正在构建...   ║
    echo  ╚══════════════════════════════════════╝
    echo.
    echo 首次使用需要构建可执行文件，请稍候...
    echo.

    call tools\lineage\build.bat

    if exist "%EXE_FILE%" (
        echo.
        echo 构建完成！正在启动...
        start "" "%EXE_FILE%"
    ) else (
        echo.
        echo [ERROR] 构建失败！请检查 Python 环境和依赖。
        pause
    )
)
