@echo off
chcp 65001 >nul
setlocal

set "MAIN_DIR=%~dp0..\.."
set "QL_DIR=%~dp0"

:ask_message
set "COMMIT_MSG="
set /p COMMIT_MSG="请输入提交信息 (留空则用日期): "
if "%COMMIT_MSG%"=="" (
    for /f "tokens=1-6 delims=/-:. " %%a in ("%date% %time%") do set "COMMIT_MSG=update %%a-%%b-%%c %%d:%%e"
)

echo.
echo ========================================
echo 📦 [1/2] 推送源码仓库: py-test
echo ========================================
cd /d "%MAIN_DIR%"
git add -A
git commit -m "%COMMIT_MSG%"
git push

echo.
echo ========================================
echo 🌐 [2/2] 部署品牌站到 PROD（护栏入口：非强推、需交互确认、部署后校验）
echo ========================================
cd /d "%QL_DIR%"
python -m shared.deploy --env prod

echo.
echo ✅ 完成! 源码已推送；品牌站经护栏入口部署（无 --force）。
pause
