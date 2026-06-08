@echo off
echo ============================================
echo  QRCode 营销网站配置工具 - 一键打包脚本
echo ============================================
echo.

echo [1/2] 安装依赖...
py -3 -m pip install pyinstaller qrcode Pillow --quiet
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] 依赖安装失败
    pause
    exit /b 1
)

echo [2/2] 打包可执行文件...
py -3 -m PyInstaller --clean --noconfirm QRCodeLanding.spec
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] 打包失败
    pause
    exit /b 1
)

echo.
echo ============================================
echo  打包完成！
echo  输出文件: dist\QRCodeConfigurator.exe
echo ============================================
pause
