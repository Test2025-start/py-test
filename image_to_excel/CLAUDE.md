# ImageToExcel - 图片批量导入Excel工具

## 项目概述
将指定目录内的所有图片批量导入到 Excel 文件中，图片嵌入单元格，支持自定义列数、间距、像素等参数。

## 技术栈
- **Python 3.x**
- **openpyxl**: Excel 文件读写，图片嵌入
- **Pillow (PIL)**: 读取图片原始尺寸（不压缩）
- **Tkinter**: GUI 界面

## 核心规则

### 1. 图片必须嵌入单元格（非悬浮）
- 使用 `openpyxl.drawing.spreadsheet_drawing.OneCellAnchor` 锚定图片到单个单元格
- 配合 `AnchorMarker` 设置 col/row 位置
- 不再使用字符串式 `img.anchor = "A1"`（会生成 TwoCellAnchor，导致图片悬浮）
- 图片尺寸应适配单元格大小

### 2. 列数可配置
- 默认每行 **6 列**
- 支持 `columns` 参数在 GUI 和 CLI 中自定义
- 图片按行优先排列：先填满一行的所有列，再换到下一行

### 3. 图片间距可配置
- `spacing_x`: 图片左右水平间距（像素），默认 5px
- `spacing_y`: 图片上下垂直间距（像素），默认 5px
- 间距通过调整列宽和行高实现

### 4. 图片像素可配置
- `image_width`: 图片在 Excel 中的显示宽度（像素），**未指定时使用原图宽度**
- `image_height`: 图片在 Excel 中的显示高度（像素），**未指定时使用原图高度**
- 显示尺寸仅影响 Excel 中的呈现，不影响原图质量

### 5. 高清原图不压缩
- 直接读取原始图片文件字节嵌入 Excel
- 不调用 PIL resize/thumbnail/压缩
- `img.width` / `img.height` 仅设置显示尺寸属性，不影响嵌入的图片数据质量
- 图片字节原封不动写入 xlsx（xlsx 本质是 zip，图片以原始格式存储）

## 文件结构
```
image_to_excel/
├── __main__.py          # 入口（CLI + GUI 双模式）
├── core.py               # 核心逻辑：图片导入Excel
├── gui.py                # Tkinter GUI 界面
├── packager.py           # PyInstaller 打包脚本
├── requirements.txt      # 依赖：openpyxl, Pillow
├── CLAUDE.md             # 本文件：开发规则
├── README.md             # 使用说明
├── ImageToExcel.spec     # PyInstaller spec 文件
├── build_onefile.bat     # 打包批处理
├── test_images/          # 测试图片目录
├── dev/                  # 开发辅助脚本
└── dist/                 # 打包输出（exe）
```

## 依赖版本要求
- openpyxl >= 3.0.0
- Pillow >= 8.0.0

## 编码规范
- 函数参数默认值优先使用合理默认值
- GUI 和 CLI 共用 `core.py` 核心逻辑
- 所有图片路径使用绝对路径
- 添加充分的错误处理和用户反馈
- 排序文件名确保导入顺序一致
