## Context

团队开发流程：开发 → 自测 → 团队灰度测试 → 生产发布。灰度测试需要公开可访问的 URL，团队成员可以在手机上测试。

## 四阶段发布流程

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  1.开发   │ → │  2.自测   │ → │  3.灰度   │ → │  4.生产   │
│  本地     │    │  本地     │    │  staging  │    │ production│
│ localhost │    │ localhost │    │ 公开URL   │    │ 正式URL   │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
    开发者          开发者         团队所有人       所有用户
```

## Goals / Non-Goals

**Goals:**
- 灰度环境公开可访问（手机可测试）
- 团队成员可以测试一段时间
- 确认无误后才发布到生产
- 流程简单，管理后台可操作

**Non-Goals:**
- 不需要复杂的 CI/CD
- 不需要独立服务器
- 不需要用户登录才能访问灰度

## Decisions

### Decision 1: 使用 tyla-rita-brand-site 仓库的子目录

在同一个仓库中：
- `/` (根目录) → 生产环境
- `/staging/` (子目录) → 灰度环境

**理由**：
- 不需要额外仓库
- 同一个域名，方便管理
- GitHub Pages 支持子目录

### Decision 2: 灰度 URL 规划

| 环境 | URL |
|------|-----|
| 生产 | https://test2025-start.github.io/tyla-rita-brand-site/ |
| 灰度 | https://test2025-start.github.io/tyla-rita-brand-site/staging/ |
| 管理后台(生产) | https://test2025-start.github.io/tyla-rita-brand-site/admin/ |
| 管理后台(灰度) | https://test2025-start.github.io/tyla-rita-brand-site/staging/admin/ |

### Decision 3: 管理后台添加两个按钮

- "📁 部署到灰度" — 推送到 staging 子目录
- "🚀 发布到生产" — 从 staging 合并到生产

**理由**：
- 流程清晰
- 不容易误操作
- 管理后台一站式操作

### Decision 4: 灰度环境独立配置

灰度环境有独立的 config.js，不影响生产。

**理由**：
- 灰度可能有新功能配置
- 生产保持稳定
- 测试通过后再同步到生产

## 工作流程

### 开发者操作
1. 本地开发：`python -m admin` → http://localhost:5000/app
2. 本地自测：功能正常
3. 点击"📁 部署到灰度"
4. 发送灰度 URL 给团队

### 团队测试
1. 访问灰度 URL：https://test2025-start.github.io/tyla-rita-brand-site/staging/
2. 在手机上测试功能
3. 反馈问题给开发者
4. 开发者修复后重新部署到灰度

### 发布上线
1. 团队确认灰度测试通过
2. 开发者点击"🚀 发布到生产"
3. 确认发布
4. 验证生产环境

## Risks / Trade-offs

| 风险 | 缓解措施 |
|------|----------|
| staging 子目录占用空间 | 定期清理 |
| 灰度配置和生产不同步 | 发布前同步配置 |
| 团队成员不知道灰度 URL | 管理后台显示灰度链接 |
