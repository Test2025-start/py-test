## Context

项目存在两套独立部署路径：

1. **前端 SPA 部署**（`template/admin/index.html`）- 通过 GitHub Contents API 直接上传 `config.live.js`、`index.html`、`admin/index.html`。配置存储在浏览器 localStorage，部署日志也在 localStorage。
2. **后端 Flask 部署**（`admin/app.py` + `shared/deploy.py`）- 通过 git clone + push 部署。Python logging 只输出到控制台，关闭窗口即丢失。

用户昨晚在 PROD admin 后台批量上传产品图片后部署失败。调查发现：
- `audit.log` 只有登录记录，无部署日志（审计日志只在成功后写入）
- Python logging 无 FileHandler，错误信息已丢失
- 前端部署日志在浏览器 localStorage，服务端无法查看
- 部署失败最可能原因：`config.live.js` 过大（base64 图片撑大配置文件，GitHub Contents API 超时或 413）

**关键文件**：
- `template/admin/index.html` 第 1232-1345 行 - 前端 `generateSite()` 部署函数
- `template/admin/index.html` 第 1348-1391 行 - `uploadFile()` 函数
- `admin/app.py` 第 30-36 行 - logging 配置（无 FileHandler）
- `admin/app.py` 第 78-92 行 - `_audit_log()` 只记录成功
- `shared/deploy.py` 第 21-165 行 - 后端 `deploy_to_github()`

## Goals / Non-Goals

**Goals:**
- 部署前预检 `config.live.js` 文件大小，超阈值时阻止部署并给出明确指引
- 部署日志持久化到服务端文件，不再依赖浏览器 localStorage
- 部署失败时审计日志也记录失败原因
- 前端部署失败时将错误详情上报到后端 API
- 未配置 ImgBB Key 时在批量上传环节显示警告

**Non-Goals:**
- 不合并前端 SPA 和后端 Flask 两套部署路径（架构改动过大）
- 不实现部署重试机制（复杂度高，先解决可观测性）
- 不修改 ImgBB 上传逻辑本身（只增加引导提示）
- 不修改后端 git push 部署的核心流程

## Decisions

### 1. 预检：config.live.js 大小阈值校验

**决策**：在 `generateSite()` 第 1288 行生成 `js` 字符串后、第 1291 行 `try` 块前，检查 `js.length`。阈值设为 **512KB**（524288 字符）。超过时阻止部署，显示错误消息引导用户启用 ImgBB 或减少图片。

**理由**：GitHub Contents API 对 PUT 请求体有大小限制（实际约 1MB 含 base64 编码开销）。config.live.js 超过 512KB 时上传成功率显著下降（超时或 413）。512KB 足以容纳正常文本配置 + 少量小图 base64。

**备选**：动态检测网络速度估算超时 - 过于复杂且不可靠。

### 2. 服务端日志文件

**决策**：
- 后端 `admin/app.py` 新增 `logging.FileHandler`，写入 `admin/_data/logs/admin.log`
- 新增 `/api/deploy-log` POST 端点，接收前端部署日志并写入 `admin/_data/logs/deploy.log`
- `shared/deploy.py` 的 `deploy_to_github()` 在每个步骤（clone/commit/push）写入 `deploy.log`

**理由**：文件日志持久化、可追溯、不依赖浏览器。前端通过 API 上报避免跨域问题（前端 SPA 部署在 GitHub Pages 上，后端在本地或服务器）。

**备选**：前端日志写入 GitHub Issues - 需要额外 Token 权限，过于复杂。

### 3. 前端日志上报 API

**决策**：新增 `POST /api/deploy-log`，body 为 `{ status, env, error_msg, config_size, version, timestamp }`。前端在 `generateSite()` 的 catch 块（第 1335 行）和成功块（第 1328 行）调用此 API。API 不需要认证（部署日志不敏感），但限制 body 大小 < 10KB。

**理由**：前端 SPA 部署在 GitHub Pages 上，无法直接写文件。通过后端 API 上报是唯一持久化方式。但如果后端未运行（纯 GitHub Pages 场景），上报静默失败不影响部署流程本身。

### 4. 审计日志补全

**决策**：`admin/app.py` 的 `_audit_log()` 函数保持不变，但在部署失败的路由中（`/api/deploy-prod` 等）增加 `_audit_log(action="deploy_fail", details=error_msg)` 调用。

### 5. ImgBB 未配置警告

**决策**：在 `renderBatchUploadArea()` 函数（第 469 行）中，检查 `imgbbKey` 是否为空。为空时在批量上传区域顶部显示黄色警告条：`⚠️ 未配置 ImgBB API Key，图片将以 base64 存储在配置中，可能导致 localStorage 溢出或部署失败。建议在「生成 & 部署」页面配置 ImgBB Key。`

## Risks / Trade-offs

- **[风险] 前端上报 API 在后端未运行时不可用** -> 上报静默失败（try-catch 包裹），不影响部署本身。日志丢失但不阻塞流程。
- **[风险] 512KB 阈值可能误判** -> 正常文本配置 + 产品数据通常 < 50KB。只有包含 base64 图片时才会超阈值，此时阻止部署是正确行为。
- **[风险] 日志文件无限增长** -> 使用 `RotatingFileHandler`（maxBytes=1MB, backupCount=5）自动轮转。
- **[风险] /api/deploy-log 无认证可能被滥用** -> 限制 body 大小 < 10KB，只接受 POST，CORS 限制为同源。非敏感信息（不含 Token）。
