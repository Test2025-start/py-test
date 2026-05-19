@echo off
chcp 65001 >nul
setlocal

echo === LineageWeb Test Launcher ===
del /q "%USERPROFILE%\lineage_debug.log" 2>nul

:: 启动 exe（hide-late 模式会自动隐藏控制台）
start "" "d:\599663\tylaChoi\py-test\dist\LineageWeb.exe"

echo EXE launched. Waiting...
timeout /t 30 >nul

echo === Checking log ===
type "%USERPROFILE%\lineage_debug.log" 2>nul

echo.
echo === Checking process ===
tasklist | findstr /i "Lineage" 2>nul

endlocal
