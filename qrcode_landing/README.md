# QRCode 营销网站配置工具

一键生成 **Mejuri 风格**的个人营销网站。配置品牌、产品、联系方式，输出纯静态站点，直接部署到 GitHub Pages。

## 快速开始

### 方式一：使用打包好的 EXE（推荐给非技术人员）
1. 下载 `QRCodeConfigurator.exe`
2. 双击运行，在 GUI 中填写品牌、产品、联系方式
3. 点击「一键生成营销网站」
4. 将生成的 `output/` 文件夹部署到 GitHub Pages

### 方式二：Python 源码运行
```bash
# 安装依赖
pip install qrcode[pil] Pillow

# 启动 GUI
cd qrcode_landing
python -m configurator

# 或 CLI 模式
python -m configurator --config config.json --output ./my-website
```

## 网站预览

生成的网站包含以下区块：
- **固定导航栏** + 浮动 WhatsApp 按钮
- **Hero 全屏大图** + 品牌标语 + CTA
- **产品展示**（分类过滤 + 网格布局）
- **品牌故事** / 关于我们
- **联系方式**（微信 + WhatsApp + 个人网站 + 邮箱）
- **页脚**

## 部署

1. 将 `output/` 目录内容推送到 GitHub 仓库
2. 在仓库 Settings → Pages 中启用 GitHub Pages
3. 用二维码生成工具将部署后的 URL 生成二维码

## 打包

```bash
cd configurator
build_onefile.bat
# 输出: dist/QRCodeConfigurator.exe
```

## 目录结构

```
qrcode_landing/
├── configurator/          # 配置工具（可打包为 .exe）
├── template/              # 网站模板
│   └── index.html
├── output/                # 生成的网站
├── PLAN.md                # 完整方案文档
├── SKILL.md               # 技能描述
├── CLAUDE.md              # 开发规则
└── README.md
```
