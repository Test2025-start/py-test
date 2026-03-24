# 批量图片水印工具（watermark_tool）

该工具位于 `py-test/watermark_tool`，支持：
- 批量添加文字水印
- 批量去除固定区域水印（inpaint 修复）
- 命令行版 + GUI 版
- Windows/macOS 分别打包为免环境运行程序
- GUI 支持进度条、预览、暂停/继续/停止、失败清单导出、参数自动保存

---

## 0) 目录结构

```text
watermark_tool/
  __init__.py
  __main__.py
  app.py
  cli.py
  core.py
  gui.py
  requirements.txt
  build_onefile.bat
  build_gui_onefile.bat
  build_onefile_mac.sh
  build_gui_onefile_mac.sh
  release_windows.bat
  release_macos.sh
  README.md
```

---

## 1) 开发环境准备（详细步骤）

### 1.1 Windows

1. 打开 PowerShell，进入项目根目录：

```powershell
cd D:\599663\tylaChoi\py-test
```

2. 安装依赖：

```powershell
py -m pip install -r .\watermark_tool\requirements.txt
```

3. 验证命令行入口：

```powershell
py -m watermark_tool --help
```

如果能看到 `add/remove` 两个子命令，说明安装成功。

### 1.2 macOS

1. 打开终端，进入项目根目录：

```bash
cd /path/to/py-test
```

2. 安装依赖：

```bash
python3 -m pip install -r ./watermark_tool/requirements.txt
```

3. 验证入口：

```bash
python3 -m watermark_tool --help
```

---

## 2) 本地运行（开发调试）

### 2.1 命令行版：批量添加水印

```powershell
py -m watermark_tool add --input .\input_images --output .\out_add --text "仅内部使用"
```

常用参数：
- `--position`：`top_left/top_right/bottom_left/bottom_right/center`
- `--opacity`：透明度（0~1）
- `--font-size-ratio`：字体尺寸比例
- `--margin-ratio`：边距比例
- `--color`：RGB，例如 `255,255,255`

示例：

```powershell
py -m watermark_tool add --input .\input_images --output .\out_add --text "Demo" --position top_right --opacity 0.35 --color 255,0,0
```

### 2.2 命令行版：批量去除水印

```powershell
py -m watermark_tool remove --input .\input_images --output .\out_remove
```

调整区域参数示例：

```powershell
py -m watermark_tool remove --input .\input_images --output .\out_remove --x-ratio 0.72 --y-ratio 0.84 --w-ratio 0.24 --h-ratio 0.12
```

参数含义：
- `x-ratio/y-ratio`：去水印区域左上角比例
- `w-ratio/h-ratio`：区域宽高比例
- `dilate-px`：掩码膨胀像素
- `inpaint-radius`：修复半径

### 2.3 GUI 版（开发环境运行）

Windows：

```powershell
py -m watermark_tool.gui
```

macOS：

```bash
python3 -m watermark_tool.gui
```

GUI 使用流程：
1. 选择输入目录、输出目录
2. 选择模式（添加或去除）
3. 去除模式建议先点“预览去水印区域”
4. 点击“开始处理”
5. 可用“暂停/继续/停止”控制任务
6. 若有失败，输出目录会生成 `failed_files.txt`

---

## 3) 打包为免环境程序（双系统）

> 重要：**不能跨系统打包**。Windows 程序必须在 Windows 打，macOS 程序必须在 macOS 打。

### 3.1 Windows 打包

在 `py-test` 根目录执行：

命令行版：

```powershell
.\watermark_tool\build_onefile.bat
```

GUI 版：

```powershell
.\watermark_tool\build_gui_onefile.bat
```

产物：
- `.\dist\WatermarkTool.exe`
- `.\dist\WatermarkToolGUI.exe`

### 3.2 macOS 打包

先赋权：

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

产物：
- `./dist/WatermarkTool`
- `./dist/WatermarkToolGUI`

---

## 4) 一键生成发布包（zip）

### 4.1 Windows

前提：`dist` 下已存在两个可执行文件。

```powershell
.\watermark_tool\release_windows.bat
```

输出：
- `.\release\WatermarkTool_Windows.zip`

发布包中包含：
- `WatermarkTool.exe`
- `WatermarkToolGUI.exe`
- `README.md`

### 4.2 macOS

前提：`dist` 下已存在 `WatermarkTool` 和 `WatermarkToolGUI`。

```bash
chmod +x ./watermark_tool/release_macos.sh
./watermark_tool/release_macos.sh
```

输出：
- `./release/WatermarkTool_macOS.zip`

---

## 5) 发送给终端用户的使用说明（可直接复制）

### Windows 用户

1. 解压 `WatermarkTool_Windows.zip`
2. 双击 `WatermarkToolGUI.exe`（推荐）
3. 选择输入/输出目录后开始处理

命令行用户可执行：

```powershell
.\WatermarkTool.exe add --input .\input_images --output .\out_add --text "仅内部使用"
.\WatermarkTool.exe remove --input .\input_images --output .\out_remove
```

### macOS 用户

1. 解压 `WatermarkTool_macOS.zip`
2. 命令行执行：

```bash
chmod +x ./WatermarkTool ./WatermarkToolGUI
./WatermarkToolGUI
```

如果遇到安全策略提示（Gatekeeper），需要在“系统设置 -> 隐私与安全性”中允许运行。

---

## 6) 本次调试记录（已执行）

在当前 Windows 开发机，已执行并通过：

1. 依赖安装：
```powershell
py -m pip install -r .\watermark_tool\requirements.txt
```

2. CLI 帮助：
```powershell
py -m watermark_tool --help
```

3. 功能烟测（生成测试图 + 加水印 + 去水印）：
```powershell
py -c "from PIL import Image; from pathlib import Path; p=Path('watermark_tool/demo_input'); p.mkdir(parents=True, exist_ok=True); Image.new('RGB',(640,360),(40,80,140)).save(p/'demo.jpg')"
py -m watermark_tool add --input .\watermark_tool\demo_input --output .\watermark_tool\demo_add --text "DEMO"
py -m watermark_tool remove --input .\watermark_tool\demo_add --output .\watermark_tool\demo_remove
```

4. Windows 打包：
```powershell
.\watermark_tool\build_onefile.bat
.\watermark_tool\build_gui_onefile.bat
```

5. Windows 发布包：
```powershell
.\watermark_tool\release_windows.bat
```

结果：
- 成功生成 `dist/WatermarkTool.exe`
- 成功生成 `dist/WatermarkToolGUI.exe`
- 成功生成 `release/WatermarkTool_Windows.zip`

---

## 7) 注意事项

- 去水印不是通用 AI 修复，适合位置相对固定的水印。
- 不同来源图片水印位置不同，建议分批处理并先“预览区域”。
- GUI 参数会保存到 `watermark_tool/gui_config.json`，可删除后恢复默认值。

