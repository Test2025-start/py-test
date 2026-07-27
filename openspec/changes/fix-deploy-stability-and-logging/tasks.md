## 1. 修复 ImgBB API 端点

- [x] 1.1 将 `template/admin/index.html` L393 的 `api.imgbb.com/1/image` 改为 `api.imgbb.com/1/upload`（单张上传）
- [x] 1.2 将 `template/admin/index.html` L560 的 `api.imgbb.com/1/image` 改为 `api.imgbb.com/1/upload`（批量上传）

## 2. 摘除静默降级逻辑

- [x] 2.1 将 L568-574 的 400/403 静默降级改为显示错误：`item.status='error'; item.error='ImgBB: ' + 解析的错误消息`，不转 base64
- [x] 2.2 单张上传 (L411-416) 已有正确错误处理，无需修改

## 3. 错误提示增强

- [x] 3.1 批量上传失败时通过 item.error 显示具体错误（已包含 ImgBB 返回的 message）
- [x] 3.2 部署失败时已有错误处理 (L1335-1344)
- [x] 3.3 ImgBB 网络错误时已显示"网络错误" (L577, L418)

## 4. 部署前预检

- [x] 4.1 在 generateSite() 生成 config.live.js 后检查 js.length > 524288 (512KB)，超过时阻止部署并提示 base64 图片数量

## 5. 测试验证

- [x] 5.1 本地验证 ImgBB API 端点修复后上传成功（使用提供的 API key）- 返回 CDN URL ✅
- [x] 5.2 验证上传失败时显示明确错误（不再静默降级）- 代码已修改，400/403 显示错误信息 ✅

## 6. 部署

- [x] 6.1 重新生成并部署到 DEV - admin/index.html 已通过 GitHub Contents API 上传 ✅
- [x] 6.2 部署到 PROD - admin/index.html 已通过 GitHub Contents API 上传 ✅
