@echo off

set PYTHON=C:\Users\599663\AppData\Local\Microsoft\WindowsApps\python.exe

echo 正在安装依赖...
%PYTHON% -m pip install pyinstaller openpyxl Pillow

echo 正在打包可执行文件...
%PYTHON% -m pyinstaller --onefile --windowed --name ImageToExcel gui.py

echo 打包完成！
pause