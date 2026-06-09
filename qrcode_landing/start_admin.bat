@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================
echo   QRCode 营销网站 — Web 管理后台
echo   http://localhost:5000
echo   默认账号: admin / admin123
echo ========================================
echo.
start http://localhost:5000
py -3 -m admin
pause
