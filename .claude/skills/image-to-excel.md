# ImageToExcel 技能

## 描述
图片批量导入 Excel 工具 — 将指定目录中所有图片以嵌入单元格方式导入到 Excel 文件，排列成网格展示。

## 使用方式
输入 `/image-to-excel` 或在对话中说"图片导入Excel"、"批量图片转Excel"即可调用。

## 功能特性
- ✅ 图片**嵌入单元格**（非悬浮），使用 OneCellAnchor 锚定
- ✅ **高清原图**不压缩，保持原始图片质量
- ✅ 自定义列数、间距、图片像素
- ✅ 支持 GUI 和 CLI 双模式

## 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `image_dir` | (必填) | 图片源目录路径 |
| `output_excel` | (必填) | 输出 Excel 文件路径 |
| `image_width` | 原图宽度 | 图片在 Excel 中的显示宽度(像素) |
| `image_height` | 原图高度 | 图片在 Excel 中的显示高度(像素) |
| `columns` | 6 | 每行图片列数 |
| `spacing_x` | 5 | 图片水平间距(像素) |
| `spacing_y` | 5 | 图片垂直间距(像素) |

## CLI 使用示例
```bash
# 基本用法（使用默认参数）
python -m image_to_excel /path/to/images output.xlsx

# 自定义所有参数
python -m image_to_excel /path/to/images output.xlsx --columns 4 --spacing-x 10 --spacing-y 10 --width 200 --height 200

# 仅指定列数和间距
python -m image_to_excel /path/to/images output.xlsx -c 8 -sx 15 -sy 15
```

## 支持的图片格式
PNG, JPG/JPEG, GIF, BMP, TIFF, WEBP

## 依赖
- openpyxl >= 3.0.0
- Pillow >= 8.0.0

## 打包
```bash
cd image_to_excel
python packager.py
# 或
python -m PyInstaller ImageToExcel.spec
```

## 文件位置
- 核心代码: `image_to_excel/core.py`
- GUI 界面: `image_to_excel/gui.py`
- CLI 入口: `image_to_excel/__main__.py`
- 开发规则: `image_to_excel/CLAUDE.md`
