# QRCode 营销网站生成 技能

## 描述
二维码营销网站生成工具 — 配置品牌信息、产品展示、微信/WhatsApp 联系方式，一键生成 **Mejuri 风格**的完整个人营销网站（纯静态）。配置工具支持打包为独立 .exe，无环境依赖。

## 设计参考

网站模板模仿全球评分第一的 **Mejuri**（轻奢饰品电商）：
- 极致简约，大量留白，产品为视觉焦点
- 黑白灰 + 香槟金配色，衬线体标题
- 全屏 Hero + 产品分类网格 + 品牌故事 + 联系入口
- 移动优先响应式，优雅微交互

## 使用方式
输入 `/qrcode-landing` 或在对话中说"生成二维码落地页"、"营销二维码"、"制作联系二维码"即可调用。

## 功能特性

### 网站功能
- 全屏 Hero 区域（品牌大图 + 标语 + CTA 按钮）
- 产品展示区（分类过滤 + 网格布局 + hover 动效）
- 品牌故事/关于我们区块
- 微信 + WhatsApp + 个人网站 + 邮箱 联系入口
- 固定导航栏 + 平滑滚动
- 页脚（品牌信息 + 链接汇总）
- 移动优先响应式（375px - 1440px+）

### 配置工具功能
- 品牌信息管理（Logo、名称、标语、配色、字体）
- 产品管理（添加/编辑/删除、分类、价格、图片）
- 页面内容配置（Hero 图/文案、品牌故事图文）
- 联系方式配置（微信 QR、WhatsApp 号码、官网 URL、邮箱）
- 输出设置（目录、SEO 标题/描述、自定义域名）
- 一键生成完整静态站点

## 配置工具参数

### GUI 模式
双击 `QRCodeConfigurator.exe` 启动图形界面，标签页式管理所有配置。

### CLI 模式
```bash
# 从 JSON 配置文件批量生成
python -m configurator --config config.json --output ./output

# 交互式命令行
python -m configurator --interactive

# 查看帮助
python -m configurator --help
```

### JSON 配置结构
```json
{
  "brand": {
    "name": "品牌名",
    "slogan": "标语",
    "logo": "path/to/logo.png",
    "primaryColor": "#C9A96E",
    "secondaryColor": "#2D2D2D"
  },
  "hero": {
    "image": "path/to/hero.jpg",
    "title": "Hero 标题",
    "subtitle": "Hero 副标题",
    "ctaText": "探索产品",
    "ctaLink": "#products"
  },
  "products": [
    {
      "name": "产品名",
      "category": "热销推荐",
      "price": "$29.00",
      "image": "path/to/product.jpg",
      "description": "产品描述"
    }
  ],
  "about": {
    "image": "path/to/about.jpg",
    "paragraphs": ["段落1", "段落2"]
  },
  "contact": {
    "wechat": { "enabled": true, "qrImage": "path/to/qr.png" },
    "whatsapp": { "enabled": true, "phone": "8613800138000" },
    "website": { "enabled": true, "url": "https://example.com" },
    "email": { "enabled": false, "address": "" }
  }
}
```

## 支持的媒体格式

| 类型 | 格式 | 建议尺寸 |
|------|------|---------|
| Logo | PNG（透明底） | 200x60 px |
| Hero 图 | JPG/PNG/WEBP | 1200x800 px（16:9 或 4:3） |
| 产品图 | JPG/PNG/WEBP | 800x800 px（1:1） |
| 关于图 | JPG/PNG/WEBP | 600x400 px |
| 微信/WhatsApp QR | PNG | 500x500 px 以上 |
| 视频（可选） | MP4/WebM | 16:9 |

## 依赖

### 运行时（网站）
- 无依赖，纯 HTML/CSS/JS

### 打包时（配置工具）
- qrcode[pil] >= 7.4
- Pillow >= 8.0.0

### 开发时
- Python 3.8+
- PyInstaller (仅打包用)

## 打包

```bash
cd qrcode_landing/configurator
python -m PyInstaller QRCodeLanding.spec

# 或使用一键打包脚本
build_onefile.bat
```

输出产物：`dist/QRCodeConfigurator.exe`

## 部署网站

生成 `output/` 目录后，将整个目录内容上传到：

1. **GitHub Pages**：推送到 `{username}.github.io` 仓库 或 `gh-pages` 分支
2. **EdgeOne Pages**：通过 CodeBuddy 集成一键部署
3. **任何静态托管**：Vercel、Netlify、Cloudflare Pages 等
4. **自有服务器**：Nginx/Apache 静态文件服务

## 文件位置
- 配置工具核心: `configurator/core.py`
- GUI 界面: `configurator/gui.py`
- CLI 入口: `configurator/__main__.py`
- 网站模板: `template/index.html`
- 方案文档: `PLAN.md`
- 开发规则: `CLAUDE.md`
- 项目规则: `.codebuddy/rules/qrcode-landing-configurator.mdc`
