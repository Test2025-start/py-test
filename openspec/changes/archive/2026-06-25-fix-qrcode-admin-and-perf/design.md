## Context

QRCode 营销网站是一个纯静态站点，部署在 GitHub Pages 上。管理后台有两种形态：
1. **Flask 后端版** (`admin/app.py`) — 本地运行，有完整的 API 支持（`/api/upload` 等）
2. **静态 SPA 版** (`template/admin/index.html`) — 部署到 GitHub Pages，纯前端

当前问题的根源：静态 SPA 版的图片上传逻辑调用 `fetch('/api/upload', ...)` 期望有后端，但 GitHub Pages 是纯静态服务器。同时，SPA 将配置存在 `localStorage`，但线上网站从 `config.js` 文件读取，导致配置不同步。

## Goals / Non-Goals

**Goals:**
- 静态 SPA 版管理后台的图片上传功能在无后端环境下正常工作
- 用户能清楚感知配置是否已同步到线上
- 上传的图片经过压缩，config.js 文件体积可控（< 500KB）
- 管理后台加载速度优化（首屏 < 3s）

**Non-Goals:**
- 不改变 Flask 后端版的现有功能
- 不引入新的后端服务或数据库
- 不改变 GitHub Pages 部署流程
- 不实现实时配置同步（仍需手动"一键发布"）

## Decisions

### Decision 1: 图片上传改为客户端直传

**选择**: 移除对 `/api/upload` 的依赖，改为纯客户端处理

**方案 A（采用）**: 两级策略
- 有 ImgBB Key → 直传 ImgBB CDN，返回 HTTPS URL
- 无 ImgBB Key → 客户端压缩后转 base64 内联到 config

**方案 B（淘汰）**: 引入 Cloud Functions 做中转 — 增加运维复杂度，不符合纯静态架构

**理由**: 方案 A 零后端依赖，ImgBB 免费额度足够（10GB/32MB单文件），base64 作为降级方案保证可用性。

### Decision 2: 配置同步采用"脏标记 + 发布确认"模式

**选择**: 
- SPA 每次保存配置时，在页面顶部显示"⚠ 未发布"横幅
- 用户必须点击"一键发布"才能将 localStorage 配置推送到 config.js
- 发布成功后横幅消失

**理由**: 保持现有架构不变（localStorage 做暂存，config.js 做线上），通过 UI 提示消除用户困惑。

### Decision 3: 图片压缩使用 Canvas API

**选择**: 上传前通过 Canvas API 压缩图片
- 最大宽度/高度: 1200px
- JPEG 质量: 0.7
- 输出格式: JPEG（除 PNG/GIF 透明通道需求外）
- 文件大小上限: 200KB（无 ImgBB 时）、32MB（有 ImgBB 时）

**理由**: Canvas API 浏览器原生支持，零依赖，压缩效果好。

### Decision 4: 性能优化采用"配置懒加载 + 请求合并"

**选择**:
- 启动时不自动加载 config.js，等用户登录后按需加载
- 合并 session 检查和 config 加载为单次请求
- 使用 `requestIdleCallback` 延迟非关键初始化
- 缓存已加载的 config，避免重复请求

**理由**: 最小改动实现最大收益，不引入构建工具或框架。

## Risks / Trade-offs

| 风险 | 缓解措施 |
|------|----------|
| ImgBB 免费额度用尽 | base64 降级方案 + 提示用户清理旧图片 |
| Canvas 压缩可能损失图片质量 | 提供"原图上传"选项（有 ImgBB 时） |
| localStorage 容量限制（~5MB） | 有 ImgBB 时图片存 URL 而非 base64 |
| config.js 体积过大影响首屏加载 | 图片压缩 + 体积超限时警告用户 |
| GitHub API 速率限制（部署时） | 失败时指数退避重试 + 提示用户 |

## Migration Plan

1. 修改 `template/admin/index.html` 中的 `handleUpload` 函数，移除对 `/api/upload` 的依赖
2. 添加图片压缩函数 `compressImage()`
3. 添加未发布横幅 `renderUnpublishedBanner()`
4. 优化 `loadConfig()` 和 `init()` 启动流程
5. 测试：本地验证静态 SPA 所有功能正常
6. 重新生成并部署网站
