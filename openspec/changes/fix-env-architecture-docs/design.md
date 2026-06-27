## Context

项目有两套独立的环境，部署在不同的 GitHub 仓库：

### 架构总览

```
源码仓库 (py-test)
├── qrcode_landing/          ← 源码
│   ├── admin/               ← Flask 后端
│   ├── template/            ← 前端模板
│   ├── shared/              ← 共享模块
│   └── configurator/        ← 桌面工具
├── output_dev/              ← DEV 输出目录 (独立 git 仓库)
└── qrcode_landing/output/test_site/  ← PROD 输出目录 (独立 git 仓库)
```

### 环境对应关系表

| 项目 | DEV 环境 | PROD 环境 |
|------|----------|-----------|
| **网站 URL** | https://test2025-start.github.io/dev-tyla-rita-brand-site/ | https://test2025-start.github.io/tyla-rita-brand-site/ |
| **管理后台 URL** | https://test2025-start.github.io/dev-tyla-rita-brand-site/admin/ | https://test2025-start.github.io/tyla-rita-brand-site/admin/ |
| **GitHub 仓库** | https://github.com/Test2025-start/dev-tyla-rita-brand-site.git | https://github.com/Test2025-start/tyla-rita-brand-site.git |
| **部署分支** | main | gh-pages |
| **本地输出目录** | `output_dev/` | `qrcode_landing/output/test_site/` |
| **配置文件** | `admin/_data/current_config_dev.json` | `admin/_data/current_config.json` (不存在!) |
| **部署配置** | `admin/_data/deploy/.deploy_config_dev.json` | `admin/_data/deploy/.deploy_config_prod.json` (不存在!) |
| **默认账号** | admin / admin123 | admin / admin123 |

### 关键发现

1. **config.js 之前是空的** — PROD 的 config.js 在我覆盖之前就是 0 字节
2. **用户配置存在 localStorage** — 用户在管理后台配置的微信二维码等存在浏览器 localStorage 里
3. **配置从未发布到 config.js** — 用户可能没有点击"一键发布"
4. **我从 DEV 复制了配置到 PROD** — 这导致 PROD 显示了 DEV 的内容

### 当前状态

| 项目 | DEV | PROD |
|------|-----|------|
| **config.js** | ✅ 正常（10534 字节） | ✅ 已恢复（10179 字节） |
| **siteQR URL** | 指向 DEV | 指向 PROD |
| **whatsapp qrImage** | 有值 | 有值 |
| **wechat qrImage** | 空 | 空 |
| **产品分类** | Necklaces, Rings 等 | Necklaces, Rings 等 |

### 问题根因

用户的微信二维码配置存在浏览器 localStorage 里，从未发布到 config.js。当 config.js 为空时，网站显示默认配置。我从 DEV 复制配置后，PROD 显示了 DEV 的内容（没有微信二维码）。

## Goals / Non-Goals

**Goals:**
- 创建清晰的架构文档
- 修复环境隔离问题
- 验证两个环境的部署状态
- 确保 DEV 和 PROD 配置独立

**Non-Goals:**
- 不改变现有的两套环境架构
- 不合并 DEV 和 PROD 仓库
- 不修改 Flask 后端的核心逻辑

## Decisions

### Decision 1: 创建独立的架构文档

在 `openspec/changes/fix-env-architecture-docs/` 目录下创建完整的架构文档。

### Decision 2: 用户需要重新配置微信二维码

由于用户的配置存在 localStorage 里从未发布，需要用户在管理后台重新配置并点击"一键发布"。

### Decision 3: 清理 admin/ 部署目录

在部署时排除 `deploy.py`、`config_merge.py` 等后端文件。

## Risks / Trade-offs

| 风险 | 缓解措施 |
|------|----------|
| 用户配置丢失 | 引导用户重新配置并发布 |
| 部署到错误仓库 | 在部署脚本中添加仓库 URL 验证 |
