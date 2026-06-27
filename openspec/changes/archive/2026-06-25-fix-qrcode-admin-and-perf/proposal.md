## Why

QRCode 营销网站的管理后台部署到 GitHub Pages 后存在多个关键问题：
1. **图片上传失败** — 管理后台是纯静态 SPA，但上传功能依赖 `/api/upload` 服务端接口，GitHub Pages 无后端导致 404
2. **配置的图片不生效** — 管理后台将配置存在 `localStorage`，但线上网站从 `config.js` 读取，两者未同步
3. **管理后台卡顿** — 大量 base64 图片嵌入 `config.js` 导致文件体积膨胀，每次加载都尝试多个 fetch 请求
4. **并发性能隐患** — 需要评估当前架构在高并发场景下的瓶颈并提供优化方案

## What Changes

- 修复静态 SPA 管理后台的图片上传流程，改用客户端直传 ImgBB CDN 或 base64 内联，移除对 `/api/upload` 后端接口的依赖
- 添加"保存即发布"提示机制，确保用户理解 localStorage 配置需要通过"一键发布"同步到 `config.js`
- 优化管理后台加载性能：懒加载配置、减少不必要的 fetch 请求、压缩 base64 图片体积
- 添加图片压缩/缩放功能，限制 base64 图片大小上限（建议 200KB），防止 config.js 膨胀
- 添加高并发场景下的架构优化建议（CDN 缓存策略、config.js 体积控制）

## Capabilities

### New Capabilities
- `admin-image-upload-fix`: 修复管理后台图片上传功能，改为纯客户端上传（ImgBB CDN 或 base64 内联），移除服务端依赖
- `config-sync-indicator`: 配置同步状态指示器，提醒用户本地修改尚未发布到线上
- `image-compression`: 客户端图片压缩/缩放，限制上传图片大小，防止 config.js 膨胀
- `performance-optimization`: 管理后台加载性能优化（懒加载、缓存、减少请求）

### Modified Capabilities
<!-- 无需修改现有 spec，因为这是新项目 -->

## Impact

- **前端代码**: `template/admin/index.html`（静态 SPA）需要修改图片上传逻辑和性能优化
- **后端代码**: `admin/app.py` 的 `/api/upload` 接口保留但不再被静态 SPA 依赖
- **配置文件**: `config.js` 体积需要控制，避免 base64 图片导致文件过大
- **用户体验**: 添加上传进度、压缩提示、同步状态等交互反馈
- **部署流程**: 无变化，仍然是 GitHub Pages 静态部署
