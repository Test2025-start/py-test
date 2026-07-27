## Why

PROD 网站批量上传产品图片后部署失败。经调查发现**根因是 ImgBB API 端点写错**：代码中使用 `api.imgbb.com/1/image`（不存在），正确端点是 `api.imgbb.com/1/upload`。ImgBB 返回 HTTP 400 "Invalid API action"，代码随后**静默降级**为 base64，用户看到 ✅ 成功但实际所有图片都是 base64。15 张 base64 图片撑大 config.live.js 至 637KB，导致 GitHub Contents API 部署失败。

## What Changes

- **修复 ImgBB API 端点**：`/1/image` -> `/1/upload`（2 处：单张上传 L393 + 批量上传 L560）
- **摘除静默降级逻辑**：ImgBB 返回 400/403 时不再自动转 base64，而是显示 ❌ 错误并告知用户具体原因
- **错误提示增强**：上传失败时显示 HTTP 状态码 + ImgBB 返回的 error message；部署失败时显示完整错误详情
- **部署前预检**：检查 config.live.js 大小，超过 512KB 时阻止部署

## Capabilities

### New Capabilities
- `imgbb-upload-fix`: 修复 ImgBB API 端点 + 摘除静默降级 + 错误提示

### Modified Capabilities
（无）

## Impact

- `template/admin/index.html` 第 393、560 行 - API 端点修复
- `template/admin/index.html` 第 568-574 行 - 静默降级逻辑摘除
- `template/admin/index.html` 第 1335-1344 行 - 部署错误提示增强
- `template/admin/index.html` 第 1288-1291 行 - 部署前预检
