# QRCode 营销网站配置工具

## 项目概述
一个可独立打包为 .exe 的桌面工具，用户通过 GUI/CLI 配置品牌信息、产品展示、联系方式，一键生成 Mejuri 风格的完整个人营销网站（纯静态 HTML/CSS/JS）。

## 设计参考

网站模板模仿 **Mejuri**（全球评分第一的轻奢饰品电商站，评分 28/30）：
- 极致简约，大量留白，产品为视觉焦点
- 黑白灰 + 香槟金 `#C9A96E` 配色
- 衬线体标题 + 无衬线正文
- 6 区块：导航 → Hero → 产品 → 关于 → 联系 → 页脚
- 移动优先响应式

## 技术栈
- **Python 3.8+**
- **Tkinter**: GUI 界面（标准库，零额外依赖）
- **qrcode[pil]**: WhatsApp 二维码自动生成
- **Pillow (PIL)**: 图片格式校验
- **PyInstaller**: 打包为独立 .exe
- **HTML/CSS/JS**: 网站模板（纯静态，零框架依赖）

## 项目架构规则

### 1. 配置工具模块划分（三层架构）
```
configurator/__main__.py   ← 路由层：CLI/GUI 双模式切换
configurator/core.py        ← 业务层：配置校验、资源处理、网站生成
configurator/gui.py         ← 界面层：Tkinter 标签页窗口
```

- `__main__.py` 是唯一入口，根据有无命令行参数自动切换到 CLI 或 GUI 模式
- `core.py` 不依赖 `gui.py`，CLI 和 GUI 共享同一套核心逻辑
- `gui.py` 调用 `core.py` 的函数，不直接操作文件 I/O

### 2. 网站模板规则
- 模板 `template/index.html` 必须是单文件（CSS/JS 内联）
- 设计严格遵循 Mejuri 风格规范（见 `.codebuddy/rules/qrcode-landing-configurator.mdc`）
- 所有内容通过 `config.js` 的 `window.SITE_CONFIG` 对象驱动
- CSS 使用 Variables 实现主题色可配置

### 3. 资源文件处理规则
- 用户选择的图片文件**原样复制**到输出目录，不修改、不压缩
- WhatsApp 二维码默认自动生成，也可手动提供
- 微信二维码必须由用户提供（微信二维码只能在微信 App 内生成导出）
- 输出目录结构固定为 `output/assets/{images,qrcodes,videos}/`

### 4. 配置输出规则
- 所有配置序列化为 `output/config.js`，格式为 `window.SITE_CONFIG = {...};`
- 模板 HTML 通过 `<script src="config.js">` 引入配置
- 模板 HTML 内容固定，所有差异通过 config.js 控制

### 5. 打包规则（对标 image_to_excel）
- 使用 PyInstaller 的 `.spec` 文件控制打包
- 打包模式：`--onefile --windowed`，入口 `gui.py`
- `hiddenimports` 必须包含 `qrcode`, `qrcode.image.pil`, `PIL`, `PIL.Image`
- `datas` 参数将 `template/` 目录打包进 exe
- 输出名称：`QRCodeConfigurator`

## 文件结构
```
qrcode_landing/
├── configurator/                    # 配置工具
│   ├── __main__.py                  # 入口（CLI + GUI 双模式）
│   ├── core.py                      # 核心业务逻辑
│   ├── gui.py                       # Tkinter GUI（标签页）
│   ├── packager.py                  # PyInstaller 快速打包
│   ├── QRCodeLanding.spec           # PyInstaller spec
│   ├── build_onefile.bat            # 一键打包
│   └── requirements.txt             # Python 依赖
├── template/                        # 网站模板
│   └── index.html                   # 单文件 H5 模板
├── output/                          # 默认输出目录（gitignore）
├── CLAUDE.md                        # 本文件：开发规则
├── SKILL.md                         # 技能描述
├── PLAN.md                          # 方案文档
├── README.md                        # 用户使用说明
└── .codebuddy/
    └── rules/
        └── qrcode-landing-configurator.mdc  # 项目规则
```

## 依赖版本要求
- qrcode[pil] >= 7.4
- Pillow >= 8.0.0

## 编码规范
- 函数参数默认值优先使用合理默认值
- GUI 和 CLI 共用 `core.py` 核心逻辑
- 所有文件路径使用绝对路径处理
- 添加充分的错误处理和用户反馈（弹窗/状态栏）
- 分步操作有进度提示
- 模板 CSS 优先使用 CSS Variables，便于主题切换
