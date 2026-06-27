## 1. 图片压缩工具函数

- [x] 1.1 在 `template/admin/index.html` 中添加 `compressImage(file, maxWidth, quality)` 函数，使用 Canvas API 压缩图片，返回 Promise<Blob>
- [x] 1.2 添加 `formatFileSize(bytes)` 工具函数，用于显示友好的文件大小
- [x] 1.3 添加压缩配置常量 `MAX_WIDTH=1200`, `JPEG_QUALITY=0.7`, `MAX_SIZE_NO_IMGBB=200*1024`

## 2. 修复图片上传逻辑

- [x] 2.1 重写 `handleUpload` 函数，移除对 `/api/upload` 的 fetch 调用
- [x] 2.2 实现 ImgBB 上传路径：有 imgbbKey 时直传 ImgBB CDN（保留现有 XHR 进度逻辑）
- [x] 2.3 实现 base64 降级路径：无 imgbbKey 时先调用 `compressImage()` 压缩，再转 base64 data URL
- [x] 2.4 添加上传过程中的 loading 状态和进度指示器
- [x] 2.5 添加上传失败时的明确错误提示（区分网络错误、ImgBB 错误、文件过大）

## 3. 配置同步状态指示

- [x] 3.1 添加 `isConfigDirty` 状态标记，在 `saveConfig()` 时设为 true
- [x] 3.2 添加 `renderDirtyBanner()` 函数，在页面顶部渲染"⚠ 配置未发布到线上"警告横幅
- [x] 3.3 在 `saveConfig()` 调用后自动触发横幅显示
- [x] 3.4 在 `generateSite(true)` 成功后清除 dirty 标记并隐藏横幅
- [x] 3.5 在页面切换（`showPage`/`navigate`）时检查并显示/隐藏横幅

## 4. 发布确认增强

- [x] 4.1 在 `generateSite(true)` 调用前添加确认对话框，显示配置摘要（产品数量、品牌名称等）
- [x] 4.2 发布成功后显示"✅ 配置已同步到线上"成功提示

## 5. 性能优化 — 启动流程

- [x] 5.1 修改启动逻辑，登录界面渲染前不加载 config.js（移除启动时的 config fetch）
- [x] 5.2 将 config 加载延迟到用户成功登录之后
- [x] 5.3 添加 config 缓存机制，页面切换时复用已加载的 config（避免重复 fetch）
- [x] 5.4 移除 `loadConfig` 中的 GitHub raw URL fallback 逻辑，直接使用相对路径 `../config.js`

## 6. 性能优化 — 非关键初始化

- [x] 6.1 将部署日志加载（`renderDeployLog`）改为延迟执行（使用 setTimeout/requestIdleCallback）
- [x] 6.2 合并 session 检查和 config 加载，减少启动时请求数

## 7. 测试验证

- [ ] 7.1 验证无 ImgBB Key 时图片压缩 + base64 上传正常工作
- [ ] 7.2 验证有 ImgBB Key 时图片直传 CDN 正常工作
- [ ] 7.3 验证未发布横幅在配置修改后正确显示
- [ ] 7.4 验证发布成功后横幅消失
- [ ] 7.5 验证管理后台首屏加载时间 < 3s
- [ ] 7.6 验证 config.js 体积在图片压缩后 < 500KB
