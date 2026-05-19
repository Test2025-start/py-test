# 图片批量导入Excel工具

## 功能说明
- 批量导入目录中的图片到Excel表格单元格
- 支持动态调整导入后的图片尺寸大小
- 打包成可执行文件，无需安装Python环境即可使用

## 使用方法

### 方法一：直接运行可执行文件
1. 双击 `ImageToExcel.exe` 文件启动工具
2. 点击「浏览」按钮选择包含图片的目录
3. 点击「保存」按钮选择输出Excel文件的位置和名称
4. 设置图片的宽度和高度（默认100x100）
5. 点击「开始导入」按钮开始导入图片
6. 导入完成后会显示成功提示

### 方法二：从源代码运行
1. 安装依赖：`pip install -r requirements.txt`
2. 运行：`python gui.py`

## 支持的图片格式
- PNG
- JPG/JPEG
- GIF
- BMP

## 注意事项
1. 图片数量较多时，导入过程可能会比较耗时
2. 建议不要一次性导入过多图片，以免Excel文件过大
3. 图片尺寸不宜设置过大，否则可能导致Excel文件打开缓慢
4. 确保图片文件没有被其他程序占用

## 开发脚本

目录 [dev/](dev/)：

- `download_images.py`：下载测试图片到 `test_images/`
- `generate_images.py`：本地生成测试图片
- `test_image_to_excel.py`：按脚本内路径调用核心库做联调（运行前请修改其中的目录变量）

在仓库根执行示例：

```powershell
cd <仓库根>
py image_to_excel\dev\download_images.py
```

## 打包说明

- 运行 [build_onefile.bat](build_onefile.bat)（在 `image_to_excel` 目录下按说明执行）可打单文件 exe。
- 可选：在仓库根执行 `py -m PyInstaller image_to_excel\ImageToExcel.spec`（输出默认在 `dist/`，与 PyInstaller 惯例一致）。

## 系统要求
- Windows 7及以上版本
- 无需安装Python环境