@echo off
chcp 65001 >nul
REM ============================================================
REM   QRCode 营销网站 - Web 管理后台
REM   - 默认环境: DEV（安全）
REM   - PROD 部署经 shared.deploy 护栏入口：需交互确认、非强推、部署后校验
REM   - 命令行部署: py -m shared.deploy --env dev | prod
REM   - 环境元数据以 admin/_data/env_registry.json 为唯一权威
REM ============================================================
cd /d "%~dp0"
echo ========================================
echo   QRCode 营销网站 - Web 管理后台
echo   http://localhost:5000
echo   默认账号: admin / admin123
echo   默认环境: DEV（切到 PROD 后部署需二次确认）
echo ========================================
echo.
start http://localhost:5000
py -3 -m admin
pause
