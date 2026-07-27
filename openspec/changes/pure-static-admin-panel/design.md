## Context

当前管理后台存在两套部署机制：
1. **完整部署**（`generateSite(true)`）：纯前端实现，直接调用 GitHub Content API 上传 `config.live.js` + `index.html`，已验证可行
2. **快速部署**（`quickDeploy()`）：依赖 Flask 后端 `/api/quick-deploy` 端点中转，需要本地运行 Python 服务

`generateSite()` 中已实现的关键能力：
- `uploadFile(owner, repo, branch, path, content, msg, timeoutSec)`：通过 GitHub Content API PUT 上传文件
- `mergeConfigs(currentConfig, remoteConfig)`：配置合并（多人协作防覆盖）
- 远程配置拉取：`fetch(targetSite + 'config.live.js')` 获取线上配置
- 配置大小预检：512KB 限制，防止 base64 图片撑爆
- PROD 确认门：环境识别 + 显式确认

约束：
- 不改动现有网站页面和管理后台的 UI/功能
- 保持 DEV/PROD 环境隔离机制
- 保留所有护栏（确认门、大小预检、部署后校验）

## Goals / Non-Goals

**Goals:**
- `quickDeploy()` 完全在前端完成，不调用任何后端 API
- 管理后台可部署到 GitHub Pages `/admin/` 路径，任何设备浏览器可访问
- 快速部署仅更新 `config.live.js`，秒级生效
- 保留所有现有护栏机制

**Non-Goals:**
- 不修改网站主站（`template/index.html`）的 UI 和功能
- 不修改 Flask 后端代码（保留向后兼容，但不再作为必要依赖）
- 不引入新的外部依赖或构建工具
- 不改变配置数据结构

## Decisions

### 决策1：`quickDeploy()` 复用 `uploadFile()` 直接上传

**选择**：改造 `quickDeploy()`，直接调用 `uploadFile()` 上传 `config.live.js`

**理由**：
- `generateSite()` 已证明此方案可行
- `uploadFile()` 已处理 SHA 获取、进度、超时、错误
- 只上传一个文件（config.live.js），比完整部署更快

**替代方案**：保留后端 API，通过 ngrok 暴露 -> 需要额外工具，违背「随时可管理」目标

### 决策2：配置合并复用 `generateSite()` 中的逻辑

**选择**：在 `quickDeploy()` 中复用已有的远程配置拉取 + `mergeConfigs()` 逻辑

**理由**：
- `generateSite()` 中已实现完整的远程配置拉取和合并
- 提取为公共函数 `prepareDeployConfig()`，供 `quickDeploy()` 和 `generateSite()` 共用

**实现**：
```
prepareDeployConfig():
  1. 拉取远程 config.live.js
  2. 检测远程独有产品，询问保留/删除
  3. mergeConfigs(currentConfig, remoteConfig)
  4. 返回 { mergedConfig, diffMsg }
```

### 决策3：Token 存储在 localStorage

**选择**：GitHub Token 和 ImgBB Key 继续存储在 localStorage

**理由**：
- `generateSite()` 已使用此方式，用户已接受
- 纯静态站点无安全存储方案
- 浏览器 localStorage 对单用户场景足够

**风险**：Token 在 localStorage 中可被 JS 读取 -> 可接受（与现状一致）

### 决策4：静态管理后台部署路径

**选择**：管理后台 HTML 部署到 GitHub Pages 仓库的 `/admin/index.html`

**理由**：
- `envConfig` 已通过 URL 自动识别环境（`/dev-tyla-rita-brand-site/admin/` vs `/tyla-rita-brand-site/admin/`）
- 用户可直接访问 `https://xxx.github.io/xxx/admin/` 管理网站

## Risks / Trade-offs

- **[Token 暴露在 localStorage]** -> 与现状一致，用户已接受；建议使用 fine-grained token，仅授权 Contents 读写权限
- **[CORS 限制]** -> GitHub Content API 支持 CORS，`generateSite()` 已验证可跨域调用
- **[配置合并冲突]** -> 复用已有 `mergeConfigs()` 逻辑，已包含远程独有产品检测和保留/删除选择
- **[localStorage 容量限制]** -> 配置使用 CDN 图片 URL（非 base64），大小约 10-20KB，远低于 5MB 限制
- **[离线不可用]** -> 纯静态方案需要网络连接才能部署 -> 可接受（部署本身就需要网络）
