# 纯静态架构优化设计

> 日期: 2026-07-16
> 状态: 已批准

## 背景

当前 QRCode 营销网站存在三个核心问题：
1. **后端依赖**：管理后台的快速部署依赖本地 Flask 服务，手机/其他设备无法直接管理
2. **配置不同步**：localStorage 和 JSON 文件两份配置经常不一致
3. **网站加载慢**：GitHub Pages 在国内访问速度不理想

现有架构中，`generateSite()` 已实现纯前端 GitHub API 调用（完整部署），但 `quickDeploy()` 仍依赖 Flask 后端 `/api/quick-deploy` 端点。

## 目标

- 管理后台纯静态化，任何设备浏览器可访问，无需本地运行任何服务
- 配置单一源（localStorage），消除双份数据不一致
- 网站通过 Vercel 全球 CDN 加速，国内访问更快
- 彻底删除 Flask 后端及所有相关代码，保持代码库精简
- 不改动现有网站页面和管理后台的 UI/功能

## 非目标

- 不修改网站主站（`template/index.html`）的 UI 和功能
- 不引入新的前端框架或构建工具
- 不改变配置数据结构
- 不保留 Flask 后端作为可选工具

## 架构设计

### 整体架构

```
GitHub (存代码) ──Git推送──> Vercel (CDN托管) ──> 用户访问
                                  │
                                  ├── / ─────> 网站主页
                                  └── /admin/ > 管理后台(纯静态)

管理后台(浏览器) ──> localStorage (唯一配置源)
                 ──> GitHub Content API (部署 config.live.js)
                 ──> ImgBB API (图片上传CDN)
```

### 删除的文件

- `admin/app.py`、`admin/auth.py`、`admin/__init__.py`、`admin/__main__.py`
- `admin/requirements.txt`、`admin/templates/`（Flask 模板）
- `shared/quick_deploy.py`、`shared/deploy.py`、`shared/config_merge.py`
- `shared/env_registry.py`（环境配置硬编码到前端）
- `configurator/` 目录（桌面配置工具）
- `qrcode_landing/requirements.txt`、`Dockerfile`、`docker-compose.yml`
- `start_admin.bat`、`push_all.bat`

### 保留的文件

- `template/admin/index.html` → 改造为纯静态管理后台
- `template/index.html` → 网站主页（不变）
- `template/css/style.css` → 样式（不变）
- `template/js/main.js`、`template/js/i18n.js` → 逻辑（不变）

### 配置数据流

**单一源**：localStorage 为唯一配置存储

| 操作 | 方式 |
|------|------|
| 读取配置 | localStorage 直接读 |
| 修改配置 | 仅 localStorage |
| 快速部署 | 前端直接调 GitHub Content API |
| 完整部署 | 前端直接调 GitHub Content API（已有） |
| 图片上传 | 直接上传 ImgBB CDN |
| Token 存储 | localStorage |
| 首次访问 | 从线上 config.live.js 拉取配置初始化 |

### 部署流程

**场景1：日常内容更新**
管理后台 → 点击「⚡快速更新」→ GitHub Content API → 更新 config.live.js → Vercel 自动检测 → CDN 刷新 → 秒级生效

**场景2：模板/样式变更**
管理后台 → 点击「🚀完整部署」→ GitHub Content API → 上传 index.html + config.live.js + 资源 → Vercel 自动构建

**场景3：管理后台自身更新**
开发者 → Git 推送 GitHub → Vercel 自动构建部署 → /admin/ 路径更新

### Vercel 集成

项目结构：
```
├── index.html          ← 网站主页
├── config.live.js      ← 网站配置（动态更新）
├── admin/
│   └── index.html      ← 管理后台（纯静态）
├── css/style.css
├── js/main.js
└── assets/
```

Vercel 设置：
- Framework Preset: Other（纯静态）
- Build Command: 无需构建
- Output Directory: 根目录
- 自动部署: Git 推送即部署
- DEV 和 PROD 分别是两个 Vercel 项目，各连接对应 GitHub 仓库

### `quickDeploy()` 改造

改造前（依赖后端）：
```javascript
const resp = await fetch('/api/quick-deploy', {
  method: 'POST',
  body: JSON.stringify({confirm: true})
});
```

改造后（纯前端）：
```javascript
// 1. 拉取远程配置并合并（复用 generateSite 已有逻辑）
const { mergedConfig, diffMsg } = await prepareDeployConfig();

// 2. 生成 config.live.js 内容
const js = `window.SITE_CONFIG = ${JSON.stringify(mergedConfig)};`;

// 3. 大小预检
if (js.length > 524288) { /* 报错 */ }

// 4. 直接调用 GitHub Content API 上传
await uploadFile(owner, repo, branch, 'config.live.js', jsWithVer, msg);
```

### 安全策略

- GitHub Token：存储在 localStorage，建议使用 Fine-grained Token（仅 Contents 读写权限）
- ImgBB Key：存储在 localStorage，仅用于图片上传
- 管理后台：登录密码客户端验证，robots.txt 禁止索引，PROD 部署需显式确认

### 错误处理

- GitHub API 失败 → 显示错误 + 重试按钮
- ImgBB 上传失败 → 自动降级为 base64
- 远程配置拉取失败 → 按本地配置部署
- config.live.js > 512KB → 阻止部署，提示使用 CDN
- 首次访问（localStorage 为空）→ 从线上拉取 config.live.js 初始化

## 风险与权衡

- **Token 在 localStorage 中** → 与现状一致，使用 Fine-grained Token 降低风险
- **CORS 限制** → GitHub Content API 支持 CORS，已验证可行
- **离线不可用** → 部署本身需要网络，可接受
- **localStorage 容量** → 配置使用 CDN URL（约 10-20KB），远低于 5MB 限制
