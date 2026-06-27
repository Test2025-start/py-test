# QRCode 营销网站 — 环境架构文档

## 📋 环境对应关系总表

| 项目 | DEV 环境 | PROD 环境 |
|------|----------|-----------|
| **网站 URL** | https://test2025-start.github.io/dev-tyla-rita-brand-site/ | https://test2025-start.github.io/tyla-rita-brand-site/ |
| **管理后台 URL** | https://test2025-start.github.io/dev-tyla-rita-brand-site/admin/ | https://test2025-start.github.io/tyla-rita-brand-site/admin/ |
| **GitHub 仓库** | https://github.com/Test2025-start/dev-tyla-rita-brand-site.git | https://github.com/Test2025-start/tyla-rita-brand-site.git |
| **部署分支** | main | gh-pages |
| **本地输出目录** | `output_dev/` | `qrcode_landing/output/test_site/` |
| **配置文件** | `admin/_data/current_config_dev.json` | `admin/_data/current_config.json` |
| **部署配置** | `admin/_data/deploy/.deploy_config_dev.json` | `admin/_data/deploy/.deploy_config_prod.json` |
| **默认账号** | admin / admin123 | admin / admin123 |

## 🏗️ 架构总览

```
py-test (源码仓库)
├── qrcode_landing/                    ← 源码
│   ├── admin/                         ← Flask 后端 (本地运行)
│   │   ├── app.py                     ← Flask API
│   │   ├── auth.py                    ← 用户认证
│   │   ├── static/index.html          ← Flask 版管理后台 SPA
│   │   └── _data/                     ← 配置和数据
│   │       ├── current_config_dev.json ← DEV 配置
│   │       ├── current_config.json    ← PROD 配置 (可能不存在)
│   │       ├── deploy/                ← 部署配置
│   │       └── uploads/               ← 上传的图片
│   ├── template/                      ← 前端模板
│   │   ├── index.html                 ← 主站 SPA 模板
│   │   ├── admin/index.html           ← 管理后台 SPA 模板
│   │   ├── css/style.css              ← 主站样式
│   │   └── js/main.js, i18n.js        ← 主站逻辑
│   ├── shared/                        ← 共享模块
│   │   ├── deploy.py                  ← 增量部署逻辑
│   │   └── config_merge.py            ← 配置合并逻辑
│   ├── configurator/                  ← 桌面配置工具
│   └── output/test_site/              ← PROD 输出 (独立 git 仓库)
│       ├── index.html                 ← 主站
│       ├── config.js                  ← 配置文件
│       ├── admin/index.html           ← 管理后台
│       └── assets/                    ← 图片资源
├── output_dev/                        ← DEV 输出 (独立 git 仓库)
│   ├── index.html                     ← 主站
│   ├── config.js                      ← 配置文件
│   ├── admin/index.html               ← 管理后台
│   └── assets/                        ← 图片资源
└── openspec/                          ← 变更管理
```

## 🚀 部署方式

### 方式一：管理后台一键部署（推荐）

1. 启动 Flask 后端：`python -m admin`（端口 5000）
2. 访问 http://localhost:5000/app
3. 在管理后台切换 DEV/PROD 环境
4. 点击"一键发布"

### 方式二：手动部署

```bash
# DEV 部署
cd output_dev
git add -A
git commit -m "deploy: DEV update"
git push origin main

# PROD 部署
cd qrcode_landing/output/test_site
git add -A
git commit -m "deploy: PROD update"
git push origin gh-pages
```

## ⚠️ 重要注意事项

1. **DEV 和 PROD 是独立仓库** — 修改一个不会影响另一个
2. **PROD 配置可能不存在** — `current_config.json` 可能需要从 DEV 复制
3. **admin/ 目录会部署到 GitHub Pages** — 包含管理后台前端 SPA
4. **config.js 是静态文件** — 部署后需要等 CDN 缓存刷新（约 10 分钟）

## 🔧 常见问题

### Q: 管理后台配置了但网站没显示？
A: 需要点击"一键发布"将 localStorage 配置推送到 config.js

### Q: 批量上传报 HTTP 400？
A: ImgBB Key 无效，系统会自动降级到 base64 模式

### Q: 一键发布没反应？
A: 检查浏览器控制台（F12）是否有错误，可能是 GitHub Token 过期

### Q: DEV 和 PROD 配置不同步？
A: DEV 和 PROD 是独立环境，需要分别配置和部署
