## Context

网站已有固定访问量，需要保证线上稳定的同时支持迭代开发。

## 三环境工作流

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   本地开发   │ ──→ │   预览测试   │ ──→ │   生产发布   │
│ localhost    │     │  staging     │     │  tyla-rita   │
│ :5000/app    │     │  分支 URL    │     │  -brand-site │
└─────────────┘     └─────────────┘     └─────────────┘
     ❌                    ❌                  ✅
  不影响线上            不影响线上           正式环境
```

### 环境详情

| 环境 | 仓库/分支 | URL | 用途 |
|------|----------|-----|------|
| **本地** | py-test 本地 | http://localhost:5000/app | 开发调试 |
| **预览** | tyla-rita-brand-site / staging | https://test2025-start.github.io/tyla-rita-brand-site/staging/ | 测试验证 |
| **生产** | tyla-rita-brand-site / gh-pages | https://test2025-start.github.io/tyla-rita-brand-site/ | 正式上线 |

## Goals / Non-Goals

**Goals:**
- 生产环境稳定，不受开发影响
- 新功能可以先在预览环境测试
- 测试通过后一键发布到生产
- 本地开发不影响任何线上环境

**Non-Goals:**
- 不需要独立的 DEV 仓库
- 不需要复杂的 CI/CD 流程
- 不需要独立的服务器

## Decisions

### Decision 1: 使用 staging 分支作为预览环境

在同一个仓库（tyla-rita-brand-site）中：
- `gh-pages` 分支 → 生产环境
- `staging` 分支 → 预览环境

**理由**：
- 不需要额外仓库
- GitHub Pages 支持子目录部署
- 预览和生产使用同一个仓库，方便管理

### Decision 2: 本地开发使用 Flask 后端

本地开发时启动 Flask 后端（`python -m admin`），功能完整：
- 图片上传
- 配置管理
- 一键部署

**理由**：
- 本地有完整后端，功能不受限
- 不需要模拟 GitHub Pages 环境
- 开发效率最高

### Decision 3: 管理后台添加"部署到预览"按钮

在管理后台添加两个部署按钮：
- "📁 部署到预览" — 推送到 staging 分支
- "🚀 发布到线上" — 推送到 gh-pages 分支

**理由**：
- 用户可以在管理后台直接操作
- 不需要手动执行 git 命令
- 流程清晰，不容易出错

## 工作流程

### 日常开发
1. 启动本地 Flask 后端：`python -m admin`
2. 访问 http://localhost:5000/app
3. 修改配置、上传图片、测试功能
4. 确认无误后，点击"📁 部署到预览"

### 测试验证
1. 访问预览地址：https://test2025-start.github.io/tyla-rita-brand-site/staging/
2. 检查页面显示、功能是否正常
3. 如果有问题，回到本地修改，重新部署到预览

### 发布上线
1. 预览环境测试通过
2. 在管理后台点击"🚀 发布到线上"
3. 确认发布
4. 访问生产地址验证：https://test2025-start.github.io/tyla-rita-brand-site/

## Risks / Trade-offs

| 风险 | 缓解措施 |
|------|----------|
| staging 分支占用仓库空间 | 定期清理 staging 分支 |
| 预览和生产配置不同步 | 发布前先同步配置 |
| 用户误操作发布到生产 | 添加二次确认 |
