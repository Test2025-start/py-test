@echo off
setlocal
chcp 65001 >nul

set PYTHON=py

echo Installing dependencies...
%PYTHON% -m pip install pyinstaller openpyxl Pillow

echo Building executable...
%PYTHON% -m pyinstaller --onefile --windowed --name ImageToExcel gui.py

echo Build completed!
pause
