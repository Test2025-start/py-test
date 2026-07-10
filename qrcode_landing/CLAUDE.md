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
- **Flask**: Web 管理后台后端
- **Tkinter**: GUI 界面（标准库，零额外依赖）
- **qrcode[pil]**: WhatsApp / 站点二维码自动生成
- **Pillow (PIL)**: 图片格式校验
- **PyInstaller**: 打包为独立 .exe
- **HTML/CSS/JS**: 网站模板 + 管理后台前端（纯静态 SPA，零框架依赖）

## 项目架构规则

### 1. 配置工具模块划分（四层架构）
```
configurator/__main__.py   ← 路由层：CLI/GUI 双模式切换
configurator/core.py        ← 业务层：配置校验、资源处理、网站生成
configurator/gui.py         ← 界面层：Tkinter 标签页窗口

admin/app.py                ← Web 管理层：Flask API + 用户认证
admin/templates/            ← Web 管理页面模板
template/admin/index.html   ← 管理后台前端（纯静态 SPA）
```

- `__main__.py` 是桌面工具唯一入口，根据有无命令行参数自动切换到 CLI 或 GUI 模式
- `core.py` 不依赖 `gui.py`，CLI 和 GUI 共享同一套核心逻辑
- `gui.py` 调用 `core.py` 的函数，不直接操作文件 I/O
- `admin/` 是独立子系统，提供 Web 端配置管理与用户认证

### 2. 网站与后台模板规则
- 主站模板 `template/index.html` 必须是单文件（CSS/JS 内联），支持中/英文切换
- 管理后台前端 `template/admin/index.html` 是纯静态 SPA（CSS/JS 内联）
- 设计严格遵循 Mejuri 风格规范（见 `.codebuddy/rules/qrcode-landing-configurator.mdc`）
- 所有内容通过 `config.live.js` 的 `window.SITE_CONFIG` 对象驱动（多语言 i18n 结构）
- 管理后台通过 `config.live.js` 回显已有配置，部署时增量合并
- CSS 使用 Variables 实现主题色可配置

### 3. 资源文件处理规则
- 用户选择的图片文件**原样复制**到输出目录，不修改、不压缩
- WhatsApp 二维码默认自动生成，也可手动提供
- 微信二维码必须由用户提供（微信二维码只能在微信 App 内生成导出）
- 输出目录结构固定为 `output/assets/{images,qrcodes,videos}/`

### 4. 配置输出规则
- 所有配置序列化为 `output/config.live.js`（带上时间戳版本号），格式为 `window.SITE_CONFIG = {...};`
- 主站 HTML 通过 `<script src="config.live.js">` 引入配置
- 模板 HTML 内容固定，所有差异通过 config.live.js 控制
- 管理员部署时删除旧的 `config.js` 文件
- 增量部署：部署前拉取远程 config.live.js，深度合并本地修改，避免全量覆盖

### 5. 打包规则（对标 image_to_excel）
- 使用 PyInstaller 的 `.spec` 文件控制打包
- 打包模式：`--onefile --windowed`，入口 `gui.py`
- `hiddenimports` 必须包含 `qrcode`, `qrcode.image.pil`, `PIL`, `PIL.Image`
- `datas` 参数将 `template/` 目录打包进 exe
- 输出名称：`QRCodeConfigurator`

### 6. 环境安全护栏规则（env-safety-guardrails）
- **环境元数据唯一权威**：`admin/_data/env_registry.json` 声明每个环境（dev/prod）的 `config_file`/`repo_url`/`branch`/`output_dir`/`deploy_config_file`。代码 MUST 从注册表读取，MUST NOT 硬编码这些值。注册表加载时 schema 校验，损坏即阻断启动。
- **PROD 永不回退默认值**：`_load_config` 在 `env=prod` 且配置缺失/损坏时 MUST 抛错中止，绝不回退 `DEFAULT_CONFIG`（防止 "Your Brand" 覆盖线上）。DEV 可宽松回退。
- **部署单一入口（Flask/CLI 路径）**：所有部署经 `shared/deploy.py` 的 `deploy(env, *, confirm, output_dir)` 入口，强制：目标展示、部署前 config diff、PROD 确认门、非强推、部署后校验。`push_all.bat`/`sync_dev_to_prod.py`/`/api/deploy-prod` 全部调用它。禁用 `--force`。
- **PROD 确认门**：PROD 部署 MUST 交互确认（CLI 输入 yes）；无 `--yes` 旁路。
- **静态部署路径护栏（独立 SPA）**：生产后台 SPA 的部署目标由 `envConfig`（URL 识别环境）锁定，操作者无法通过 localStorage 改向；`generateSite(deploy=true)` 内实现部署前 diff、PROD 显式确认、部署后回拉校验。
- **文档单一真源**：`qrcode_landing/ARCHITECTURE.md` 与 `PROJECT_BLUEPRINT.md` 为规范源，各 skill 目录拷贝由 `scripts/sync_docs.py` 生成（勿手工编辑）；`sync_docs.py --check` 检测漂移（含 deploy_config vs registry 一致性），接入 `sync_dev_to_prod.py` 前置。

## 文件结构
```
qrcode_landing/
├── configurator/                    # 桌面配置工具
│   ├── __main__.py                  # 入口（CLI + GUI 双模式）
│   ├── core.py                      # 核心业务逻辑
│   ├── gui.py                       # Tkinter GUI（标签页）
│   ├── packager.py                  # PyInstaller 快速打包
│   ├── QRCodeLanding.spec           # PyInstaller spec
│   ├── build_onefile.bat            # 一键打包
│   └── requirements.txt             # Python 依赖
├── admin/                           # Web 管理后台
│   ├── __init__.py
│   ├── __main__.py                  # 入口（python -m admin）
│   ├── app.py                       # Flask 应用（API + 模板渲染）
│   ├── auth.py                      # 用户认证（SHA-256）
│   ├── requirements.txt
│   ├── _data/                       # 用户数据存储
│   └── templates/                   # Jinja2 模板
│       ├── base.html                # 布局基模板
│       ├── login.html               # 登录页
│       ├── dashboard.html           # 仪表盘
│       ├── brand.html               # 品牌编辑
│       ├── products.html            # 产品编辑
│       ├── pages.html               # 页面内容编辑
│       ├── contact.html             # 联系方式编辑
│       ├── output.html              # 输出/部署设置
│       └── users.html               # 用户管理
├── template/                        # 前端模板
│   ├── index.html                   # 主站首页（SPA，中/英文）
│   └── admin/
│       └── index.html               # 管理后台前端（纯静态 SPA）
├── output/                          # 默认输出目录（gitignore）
├── push_all.bat                     # 一键推送源码+品牌站
├── start_admin.bat                  # 启动管理后台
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
