# QRCode 营销网站生成 技能

## 描述
二维码营销网站生成工具 — 配置品牌信息、产品展示、微信/WhatsApp 联系方式，一键生成 **Mejuri 风格**的完整个人营销网站（纯静态），支持**中/英文双语切换**。提供桌面 GUI、CLI 命令行、Web 管理后台三种配置方式。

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
- 产品展示区（分类过滤 + 网格布局 + hover 动效 + 拖拽排序）
- 品牌故事/关于我们区块
- 微信 + WhatsApp + 个人网站 + 邮箱 + 站点二维码入口
- 中/英文语言切换器
- 固定导航栏 + 平滑滚动
- 页脚（品牌信息 + 链接汇总）
- 移动优先响应式（375px - 1440px+）
- 图片支持 ImgBB 图床云端存储

### 配置方式

| 方式 | 入口 | 适用场景 |
|------|------|---------|
| **Web 管理后台** | `admin/index.html`（SPA）| 手机 & 电脑通用，可视化配置 + 一键部署 |
| **桌面 GUI** | `QRCodeConfigurator.exe` | 离线环境，完整标签页 |
| **CLI 命令行** | `python -m configurator --config ...` | 批量/脚本化生成 |

### 配置工具功能
- 品牌信息管理（Logo、名称、标语、配色）
- 产品管理（添加/编辑/删除/排序、分类、价格、图片）
- 页面内容配置（Hero 图/文案、品牌故事图文）
- 联系方式配置（微信 QR、WhatsApp 号码、官网 URL、邮箱、站点二维码入口）
- 多语言设置（中/英文，所有字段支持双语）
- SEO 设置（标题/描述/关键词/OG 封面/Favicon）
- 图床上传（ImgBB API，支持高清大图，单张最大 32MB）
- 一键生成 + GitHub Pages 自动部署
- 增量部署（修改部分内容不会覆盖已有配置）

## 配置工具参数

### Web 后台模式
浏览器打开管理后台 SPA 页面，可视化配置所有内容，一键部署到 GitHub Pages。
默认账号：`admin / admin123`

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

### JSON 配置结构（多语言 i18n）
```json
{
  "i18n": { "defaultLanguage": "en", "languages": ["en", "zh"] },
  "brand": {
    "name": { "en": "Your Brand", "zh": "您的品牌" },
    "slogan": { "en": "Everyday Elegance", "zh": "优雅每一天" },
    "logo": "https://i.ibb.co/xxx/logo.jpg",
    "primaryColor": "#C9A96E",
    "secondaryColor": "#2D2D2D",
    "bgColor": "#FFFFFF",
    "accentBg": "#FAF8F5"
  },
  "navigation": [
    { "id": "home", "label": { "en": "Home", "zh": "首页" }, "href": "#home" },
    { "id": "products", "label": { "en": "Products", "zh": "产品" }, "href": "#products" },
    { "id": "about", "label": { "en": "About", "zh": "关于" }, "href": "#about" },
    { "id": "contact", "label": { "en": "Contact", "zh": "联系" }, "href": "#contact" }
  ],
  "hero": {
    "image": "https://images.pexels.com/photos/xxx.jpeg",
    "title": { "en": "Hero Title", "zh": "Hero 标题" },
    "subtitle": { "en": "Subtitle", "zh": "副标题" },
    "ctaText": { "en": "Explore", "zh": "探索产品" },
    "ctaLink": "#products"
  },
  "productsMeta": {
    "title": { "en": "Our Products", "zh": "我们的产品" }
  },
  "productCategories": [
    { "en": "All", "zh": "全部" },
    { "en": "New Arrivals", "zh": "新品上市" },
    { "en": "Best Sellers", "zh": "热销推荐" },
    { "en": "Classic", "zh": "经典系列" }
  ],
  "products": [
    {
      "name": { "en": "Pearl Necklace", "zh": "淡水珍珠项链" },
      "category": { "en": "Best Sellers", "zh": "热销推荐" },
      "price": "$29.00",
      "image": "https://images.pexels.com/photos/xxx.jpeg",
      "description": { "en": "Elegant pearls.", "zh": "优雅淡水珍珠。" }
    }
  ],
  "about": {
    "image": "https://images.pexels.com/photos/xxx.jpeg",
    "title": { "en": "About Us", "zh": "关于我们" },
    "paragraphs": [
      { "en": "Our brand was born from passion.", "zh": "我们的品牌始于对美的追求。" },
      { "en": "Every piece is carefully selected.", "zh": "每一件产品都经过精心挑选。" }
    ]
  },
  "contact": {
    "title": { "en": "Contact Us", "zh": "联系我们" },
    "wechat": {
      "enabled": true,
      "qrImage": "https://i.ibb.co/xxx/wechat-qr.jpg",
      "label": { "en": "WeChat", "zh": "微信咨询" },
      "hint": { "en": "Scan to add", "zh": "扫描二维码添加微信好友" },
      "modalTitle": { "en": "Add on WeChat", "zh": "添加微信" },
      "modalHint": { "en": "Scan the QR code", "zh": "请使用微信扫描下方二维码" }
    },
    "whatsapp": {
      "enabled": true,
      "phone": "8613800138000",
      "message": { "en": "Hello!", "zh": "你好！" },
      "qrImage": "https://i.ibb.co/xxx/whatsapp-qr.jpg",
      "label": { "en": "WhatsApp", "zh": "WhatsApp 联系" },
      "hint": { "en": "Chat on WhatsApp", "zh": "点击通过 WhatsApp 联系我们" },
      "modalTitle": { "en": "WhatsApp", "zh": "WhatsApp 联系" },
      "modalHint": { "en": "Scan or click", "zh": "扫描或点击聊天" }
    },
    "website": {
      "enabled": true,
      "url": "https://your-website.com",
      "label": { "en": "Visit Website", "zh": "访问官方网站" },
      "openNewTab": true
    },
    "email": {
      "enabled": false,
      "address": "hello@brand.com",
      "label": { "en": "Send Email", "zh": "发送邮件" }
    },
    "siteQR": {
      "enabled": true,
      "url": "https://your-site.github.io/repo/",
      "qrImage": "assets/qrcodes/site-qr.png",
      "label": { "en": "Scan to Visit", "zh": "扫码访问" },
      "hint": { "en": "QR to site", "zh": "扫码打开网站" },
      "showOnPage": true
    }
  },
  "seo": {
    "title": { "en": "Brand | Jewelry", "zh": "品牌 | 珠宝" },
    "description": { "en": "Discover handcrafted jewelry.", "zh": "发现手工珠宝。" },
    "keywords": "jewelry, accessories",
    "ogImage": "https://images.pexels.com/photos/xxx.jpeg",
    "favicon": "https://images.pexels.com/photos/xxx.jpeg"
  },
  "advanced": {
    "gaTrackingId": "",
    "showFloatingWhatsApp": true
  }
}
```

## 支持的媒体格式

| 类型 | 格式 | 建议尺寸 |
|------|------|---------|
| Logo | PNG（透明底）、JPG | 200x60 px |
| Hero 图 | JPG/PNG/WEBP | 1200x800 px（16:9 或 4:3） |
| 产品图 | JPG/PNG/WEBP | 800x800 px（1:1） |
| 关于图 | JPG/PNG/WEBP | 600x400 px |
| 微信/WhatsApp QR | PNG | 500x500 px 以上 |
| 站点 QR | PNG（自动生成） | 220x220 px |

## 依赖

### 运行时（网站）
- 无依赖，纯 HTML/CSS/JS（SPA）

### Web 管理后台
- Flask >= 2.0
- 内置用户认证（SHA-256）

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

### 一键部署（推荐）
在 Web 管理后台或桌面 GUI 中配置 GitHub Token，点击「一键发布到线上」。

### 手动部署
生成 `output/` 目录后，将整个目录内容上传到：

1. **GitHub Pages**：推送到 `{username}.github.io` 仓库 或 `gh-pages` 分支
2. **EdgeOne Pages**：通过 CodeBuddy 集成一键部署
3. **任何静态托管**：Vercel、Netlify、Cloudflare Pages 等
4. **自有服务器**：Nginx/Apache 静态文件服务

## 文件位置
- 配置工具核心: `configurator/core.py`
- GUI 界面: `configurator/gui.py`
- CLI 入口: `configurator/__main__.py`
- Web 管理后台: `admin/app.py` (后端) + `template/admin/index.html` (前端 SPA)
- 网站模板: `template/index.html`
- 方案文档: `PLAN.md`
- 开发规则: `CLAUDE.md`
- 项目规则: `.codebuddy/rules/qrcode-landing-configurator.mdc`
