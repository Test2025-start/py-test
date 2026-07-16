# QRCode 营销网站 - 环境架构文档

> 规范源。其余 skill 目录（.claude/.codebuddy/.cursor/.trae）拷贝由 `scripts/sync_docs.py` 生成，勿手工编辑。

## 📋 环境对应关系总表

> 仓库/分支/配置文件名/输出目录以 `admin/_data/env_registry.json` 为唯一权威；下表为其渲染。

| 项目 | DEV 环境 | PROD 环境 |
|------|----------|-----------|
| **网站 URL** | https://test2025-start.github.io/dev-tyla-rita-brand-site/ | https://test2025-start.github.io/tyla-rita-brand-site/ |
| **管理后台 URL** | https://test2025-start.github.io/dev-tyla-rita-brand-site/admin/ | https://test2025-start.github.io/tyla-rita-brand-site/admin/ |
| **GitHub 仓库** | https://github.com/Test2025-start/dev-tyla-rita-brand-site.git | https://github.com/Test2025-start/tyla-rita-brand-site.git |
| **部署分支** | main | gh-pages |
| **本地输出目录** | `output_dev/` | `qrcode_landing/output/test_site/` |
| **配置文件** | `admin/_data/current_config_dev.json` | `admin/_data/current_config_prod.json` |
| **部署配置（含 token）** | `admin/_data/deploy/.deploy_config_dev.json` | `admin/_data/deploy/.deploy_config_prod.json` |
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
│   │       ├── env_registry.json      ← 环境元数据唯一权威（config 文件名/仓库/分支/输出目录）
│   │       ├── current_config_dev.json ← DEV 配置
│   │       ├── current_config_prod.json ← PROD 配置
│   │       ├── deploy/                ← 部署配置（含 token）
│   │       └── uploads/               ← 上传的图片
│   ├── template/                      ← 前端模板
│   │   ├── index.html                 ← 主站 SPA 模板
│   │   ├── admin/index.html           ← 管理后台 SPA 模板（envConfig 锁定部署目标）
│   │   ├── css/style.css              ← 主站样式
│   │   └── js/main.js, i18n.js        ← 主站逻辑
│   ├── shared/                        ← 共享模块
│   │   ├── env_registry.py            ← 环境注册表加载/校验
│   │   ├── deploy.py                  ← 增量部署 + 护栏入口 deploy(env, confirm)
│   │   └── config_merge.py            ← 配置合并逻辑
│   ├── scripts/                       ← 运维脚本
│   │   ├── sync_dev_to_prod.py        ← DEV->PROD 同步（经护栏入口）
│   │   └── sync_docs.py               ← 文档单一源同步 + drift 检测
│   ├── configurator/                  ← 桌面配置工具
│   └── output/test_site/              ← PROD 输出 (独立 git 仓库)
│       ├── index.html                 ← 主站
│       ├── config.live.js             ← 线上配置
│       ├── admin/index.html           ← 管理后台
│       └── assets/                    ← 图片资源
├── output_dev/                        ← DEV 输出 (独立 git 仓库)
└── openspec/                          ← 变更管理
```

## 🚀 部署方式

### 方式一：快速部署（推荐，秒级生效）

仅更新配置文件，不重新生成整个网站。适合日常内容更新（产品增删、文案修改、联系方式调整等）。

**管理后台操作**：
1. 启动 Flask 后端：`python -m admin`（端口 5000）
2. 访问 http://localhost:5000/app
3. 修改配置后，点击"⚡ 快速更新配置"按钮
4. PROD 环境需确认，配置通过 GitHub Content API 直接更新

**命令行操作**：
```bash
# 快速更新配置（秒级生效）
cd qrcode_landing
python -m shared.quick_deploy --env prod
```

**优势**：
- ⚡ 配置秒级生效，无需等待 Git 推送
- 📦 不影响网站代码和其他文件
- 🛡️ 同样经过护栏入口：目标展示、确认门

### 方式二：完整部署（含代码更新）

重新生成整个网站并部署。适合模板/样式/功能变更时使用。

**管理后台操作**：
1. 启动 Flask 后端：`python -m admin`（端口 5000）
2. 访问 http://localhost:5000/app
3. 点击"🚀 完整部署（含代码更新）"按钮

**命令行操作**：
```bash
# DEV 部署
cd qrcode_landing
python -m shared.deploy --env dev

# PROD 部署（交互式确认，非强推，部署后校验）
cd qrcode_landing
python -m shared.deploy --env prod
```

### 方式三：源码 + 品牌站一键推送

`push_all.bat`：推送源码到 py-test 仓库 + 经 `shared.deploy` 部署品牌站到 PROD（已移除 `--force`）。

## ⚠️ 重要注意事项

1. **DEV 和 PROD 是独立仓库** - 修改一个不会影响另一个。
2. **环境元数据权威** - 仓库/分支/配置文件名以 `admin/_data/env_registry.json` 为准；代码不硬编码。注册表 schema 校验失败即阻断启动。
3. **PROD 永不回退默认值** - `current_config_prod.json` 缺失或损坏时系统 fail-loud（抛错中止），绝不回退 DEFAULT_CONFIG 覆盖线上。
4. **PROD 部署需确认** - 所有 PROD 部署经 `shared.deploy.deploy()` 护栏入口，强制目标展示 + 部署前 diff + 交互确认 + 部署后校验；禁用 `--force`。
5. **独立 SPA 部署目标锁定** - 生产后台（GitHub Pages 上的 SPA）部署目标由 `envConfig`（URL 识别环境）锁定，操作者无法通过 localStorage 改向。
6. **config.live.js 是静态文件** - 部署后可能需等 CDN 缓存刷新（约 10 分钟）；部署后校验会提示。

## 🔧 常见问题

### Q: 管理后台配置了但网站没显示？
A: 需要点击"一键发布"将配置推送到 `config.live.js`。

### Q: 批量上传报 HTTP 400？
A: ImgBB Key 无效，系统会自动降级到 base64 模式。

### Q: 一键发布没反应？
A: 检查浏览器控制台（F12）是否有错误，可能是 GitHub Token 过期。

### Q: PROD 部署报"PROD 配置文件缺失"？
A: `current_config_prod.json` 不存在或损坏。系统 fail-loud 拒绝回退默认值。请从线上 `config.live.js` 反向提取或从 DEV 调整后创建，再重试。
