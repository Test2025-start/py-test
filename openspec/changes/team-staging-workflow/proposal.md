## Why

团队开发流程需要：
1. **开发自测** — 开发者本地测试通过
2. **团队灰度测试** — 其他成员在手机上测试一段时间
3. **确认发布** — 团队确认无误后才发布到线上

**核心需求**：灰度测试环境必须是**公开可访问的 URL**，团队成员可以在手机上直接访问测试。

## What Changes

建立**四阶段发布流程**：

| 阶段 | 环境 | URL | 谁能访问 | 目的 |
|------|------|-----|---------|------|
| 1. 开发 | 本地 | localhost:5000 | 开发者 | 功能开发 |
| 2. 自测 | 本地 | localhost:5000 | 开发者 | 功能验证 |
| 3. 灰度 | staging | 公开 URL | 团队所有人 | 手机测试 |
| 4. 生产 | production | 正式 URL | 所有用户 | 正式上线 |

## Capabilities

### New Capabilities
- `team-staging-workflow`: 团队灰度发布流程，支持公开 staging 环境

### Modified Capabilities

## Impact

- **仓库结构** — PROD 仓库需要 staging 分支
- **管理后台** — 添加"部署到灰度"和"发布到生产"按钮
- **URL 规划** — staging 和 production 使用不同 URL
- **团队协作** — 团队成员需要知道灰度 URL
