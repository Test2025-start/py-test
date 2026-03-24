# 批量图片水印工具（watermark_tool）

支持：
- 批量添加文字水印
- 批量去除固定区域水印（inpaint 修复）
- 打包成单文件 `WatermarkTool.exe`，可发到其他 Windows 终端直接使用
- 提供 GUI 版本（双击打开界面，无需命令行）
- GUI 支持处理进度条与去水印区域预览
- GUI 支持暂停/继续/停止、失败清单导出、参数自动保存

---

## 1) 本地运行（开发阶段）

在项目根目录执行：

```powershell
py -m pip install -r .\watermark_tool\requirements.txt
```

### 批量添加水印

```powershell
py -m watermark_tool add --input .\input_images --output .\out_add --text "仅内部使用"
```

可选参数：
- `--position`：`top_left/top_right/bottom_left/bottom_right/center`
- `--opacity`：透明度（0~1）
- `--font-size-ratio`：字体占图像尺寸比例
- `--margin-ratio`：边距比例
- `--color`：RGB，例如 `255,255,255`

示例：

```powershell
py -m watermark_tool add --input .\input_images --output .\out_add --text "Demo" --position top_right --opacity 0.35 --color 255,0,0
```

### 批量去除水印

```powershell
py -m watermark_tool remove --input .\input_images --output .\out_remove
```

去水印默认按右下角常见区域处理，可调整区域比例：

```powershell
py -m watermark_tool remove --input .\input_images --output .\out_remove --x-ratio 0.72 --y-ratio 0.84 --w-ratio 0.24 --h-ratio 0.12
```

参数说明：
- `x-ratio/y-ratio`：水印区域左上角（相对宽高比例）
- `w-ratio/h-ratio`：水印区域宽高（相对宽高比例）
- `dilate-px`：掩码膨胀像素（扩大修复区域）
- `inpaint-radius`：修复半径

---

## 2) 双系统打包（Windows + macOS）

### Windows 打包（在 Windows 机器执行）

```powershell
.\watermark_tool\build_onefile.bat
```

打包完成后产物在：

`.\dist\WatermarkTool.exe`

你可以把这个 `exe` 拷贝到其他 Windows 机器直接运行（通常不需要再安装 Python）。

### GUI 版本打包（推荐给非技术同事）

```powershell
.\watermark_tool\build_gui_onefile.bat
```

打包完成后产物：

`.\dist\WatermarkToolGUI.exe`

双击即可打开图形界面，选择输入输出目录后点“开始处理”。

GUI 新增能力：
- 可点击“暂停/继续”控制批量任务
- 可点击“停止”在当前图片处理后安全中止任务
- 若有失败文件，会在输出目录自动生成 `failed_files.txt`
- 会自动保存上次参数到 `watermark_tool/gui_config.json`，下次启动自动加载

### macOS 打包（在 macOS 机器执行）

先给脚本执行权限：

```bash
chmod +x ./watermark_tool/build_onefile_mac.sh
chmod +x ./watermark_tool/build_gui_onefile_mac.sh
```

命令行版：

```bash
./watermark_tool/build_onefile_mac.sh
```

GUI 版：

```bash
./watermark_tool/build_gui_onefile_mac.sh
```

产物位置：

- `./dist/WatermarkTool`
- `./dist/WatermarkToolGUI`

> 注意：Windows 产物需在 Windows 打包，macOS 产物需在 macOS 打包。PyInstaller 不能直接跨系统打包。

---

## 3) EXE 使用方式

```powershell
.\WatermarkTool.exe add --input .\input_images --output .\out_add --text "仅内部使用"
.\WatermarkTool.exe remove --input .\input_images --output .\out_remove
```

GUI 版：

```powershell
.\WatermarkToolGUI.exe
```

macOS 对应：

```bash
./WatermarkTool
./WatermarkToolGUI
```

---

## 4) 注意事项

- 去水印不是“通用 AI 还原”，当前方案适合 **位置相对固定** 的水印批处理。
- 不同来源图片水印位置不一致时，需要分批次调 `x/y/w/h` 比例。
- 若是透明 PNG 水印、复杂背景，修复效果会受图像内容影响。

