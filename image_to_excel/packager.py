import os
import subprocess

# 安装依赖
print("正在安装依赖...")
subprocess.run(["python", "-m", "pip", "install", "pyinstaller", "openpyxl", "Pillow"])

# 打包可执行文件
print("正在打包可执行文件...")
subprocess.run(["python", "-m", "pyinstaller", "--onefile", "--windowed", "--name", "ImageToExcel", "gui.py"])

print("打包完成！")
print("可执行文件位于 dist 目录中")