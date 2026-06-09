@echo off
chcp 65001 >nul
setlocal

set "MAIN_DIR=%~dp0..\.."
set "SITE_DIR=%~dp0output\test_site"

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
echo 🌐 [2/2] 推送品牌站仓库: tyla-rita-brand-site
echo ========================================
cd /d "%SITE_DIR%"
git checkout gh-pages 2>nul || git checkout -b gh-pages
git add -A
git commit -m "%COMMIT_MSG%"
git push origin gh-pages --force

echo.
echo ✅ 两个仓库全部推送完成!
pause
