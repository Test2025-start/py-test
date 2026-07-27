## Why

当前管理后台的快速部署功能依赖本地 Flask 后端（`/api/quick-deploy`），导致用户必须在本地运行 Python 服务才能更新网站配置。这违背了「网站已上公网、随时可管理」的初衷——用户在手机或其他设备上无法直接管理网站内容。而完整部署（`generateSite`）早已是纯静态的，直接调用 GitHub Content API，证明该方案完全可行。现在需要让快速部署也摆脱后端依赖，实现真正的「任何设备、浏览器打开即可管理」。

## What Changes

- **改造 `quickDeploy()` 函数**：移除对 `/api/quick-deploy` 后端 API 的依赖，改为直接调用 GitHub Content API 更新 `config.live.js`，与 `generateSite()` 共用 `uploadFile()` 逻辑
- **配置合并逻辑前置到前端**：将原本在后端完成的远程配置拉取与合并逻辑，复用 `generateSite()` 中已有的 `mergeConfigs()` 前端实现
- **保留所有护栏机制**：PROD 环境确认门、配置文件大小预检（512KB）、部署后校验提示等全部在前端保留
- **配置存储统一为 localStorage**：不再依赖服务端 JSON 文件，配置完全存储在浏览器 localStorage 中
- **静态管理后台部署到 GitHub Pages `/admin/` 路径**：用户可通过 `https://xxx.github.io/xxx/admin/` 直接访问
- **移除 Flask 后端依赖**：管理后台不再需要本地运行 Python 服务（Flask 后端代码保留但不再作为必要依赖）

## Capabilities

### New Capabilities
- `static-quick-deploy`: 纯前端快速部署能力——直接从浏览器调用 GitHub Content API 更新配置文件，无需后端中转，秒级生效

### Modified Capabilities
（无已有 spec 需要修改）

## Impact

- **`template/admin/index.html`**: `quickDeploy()` 函数重构，移除 `/api/quick-deploy` 调用，改用 `uploadFile()` 直接上传
- **`admin/static/index.html`**: 同步更新静态文件版本
- **`admin/app.py`**: `/api/quick-deploy` 端点保留但标记为可选（向后兼容），不再作为必要依赖
- **部署流程**: 管理后台可直接部署到 GitHub Pages `/admin/`，用户无需本地运行任何服务
- **安全性**: GitHub Token 存储在浏览器 localStorage 中（与完整部署方式一致，已有先例）
- **兼容性**: 不影响现有网站页面和管理后台的 UI/功能
