# QRCode 营销网站配置工具

一键生成 **Mejuri 风格**的个人营销网站。配置品牌、产品、联系方式，输出纯静态站点，直接部署到 GitHub Pages。支持多语言（中/英文）。

## 使用方式

### 方式一：Web 管理后台（推荐，手机&电脑通用）
1. 打开 `https://{username}.github.io/{repo}/admin/`
2. 在后台可视化配置品牌、产品、页面、联系方式
3. 点击「🚀 一键发布到线上」自动部署到 GitHub Pages

默认账号：`admin / admin123`

### 方式二：桌面 EXE（离线使用）
1. 下载 `QRCodeConfigurator.exe`
2. 双击运行，标签页式管理所有配置
3. 支持「仅生成网站」或「一键生成并发布」到 GitHub Pages

### 方式三：Python CLI 模式
```bash
pip install qrcode[pil] Pillow

# 启动 GUI
cd qrcode_landing
python -m configurator

# CLI 批量生成
python -m configurator --config config.json --output ./my-website

# 启动 Web 管理后台
python -m admin
```

## 网站预览

生成的网站包含以下区块（支持中/英文切换）：
- **固定导航栏** + 语言切换器 + 浮动 WhatsApp 按钮
- **Hero 全屏大图** + 品牌标语 + CTA
- **产品展示**（分类过滤 + 网格布局 + 拖拽排序）
- **品牌故事** / 关于我们
- **联系方式**（微信 + WhatsApp + 个人网站 + 邮箱 + 站点二维码入口）
- **页脚**

## 核心特性

| 特性 | 说明 |
|------|------|
| 🌐 多语言 | 中/英文双语切换，所有字段支持 i18n |
| 🖼️ 图床上传 | 支持 ImgBB 图床，图片云端存储无需本地维护 |
| 📱 移动管理 | Web 管理后台，手机端可完成全部配置与发布 |
| 🚀 一键部署 | 配置 → GitHub Pages 全自动推送 |
| 🔗 站点 QR | 自动生成网站入口二维码（扫码直达） |
| 🔀 增量部署 | 修改部分内容不会覆盖已有配置 |

## 部署

**Web 后台一键部署**（推荐）：
在管理后台「生成 & 部署」页填写 GitHub Token，点击一键发布。

**手动部署**：
1. 将 `output/` 目录内容推送到 GitHub 仓库
2. 在仓库 Settings → Pages 中启用 GitHub Pages（gh-pages 分支）

## 打包

```bash
cd configurator
build_onefile.bat
# 输出: dist/QRCodeConfigurator.exe
```

## 目录结构

```
qrcode_landing/
├── configurator/          # 桌面配置工具（可打包为 .exe）
│   ├── core.py            # 核心业务逻辑
│   ├── gui.py             # Tkinter GUI
│   └── __main__.py        # CLI/GUI 双模式入口
├── admin/                 # Web 管理后台（Flask）
│   ├── app.py             # 后端 API
│   ├── auth.py            # 用户认证
│   └── templates/         # 管理页面模板
├── template/              # 前端网站模板
│   ├── index.html         # 营销网站首页（单文件 SPA）
│   └── admin/
│       └── index.html     # 管理后台前端（纯静态 SPA）
├── output/                # 生成的网站
├── PLAN.md                # 完整方案文档
├── SKILL.md               # 技能描述
├── CLAUDE.md              # 开发规则
└── README.md
```
