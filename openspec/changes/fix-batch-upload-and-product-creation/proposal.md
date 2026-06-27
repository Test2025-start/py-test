## Why

批量上传功能存在两个严重问题：
1. **上传失败 (HTTP 400)** — `uploadBatchItem` 函数在 `imgbbKey` 为空时仍尝试调用 ImgBB API，没有正确降级到 base64 模式
2. **上传后无法创建产品** — 批量上传只上传图片到临时区域，没有"上传后填写产品信息"的流程，用户不知道如何创建产品

## What Changes

- 修复 `uploadBatchItem` 函数，确保无 ImgBB Key 时正确降级到 base64
- 重新设计批量上传流程：上传图片 → 显示已上传图片列表 → 逐个填写产品信息 → 批量创建产品
- 添加"从已上传图片创建产品"功能，用户可以从批量上传的图片中选择并填写产品详情

## Capabilities

### New Capabilities
- `batch-upload-fix`: 修复批量上传的 base64 降级逻辑
- `product-creation-from-upload`: 从已上传图片批量创建产品的完整流程

### Modified Capabilities

## Impact

- `template/admin/index.html` — 修改批量上传逻辑和产品管理页面
- `admin/static/index.html` — 同步修改（如果存在）
- 两个仓库（DEV + PROD）都需要部署
