## Context

当前有三个 Git 仓库：
1. **py-test** — 源码仓库
2. **dev-tyla-rita-brand-site** — DEV 环境（main 分支）
3. **tyla-rita-brand-site** — PROD 环境（gh-pages 分支）

DEV 仓库有最新的功能（批量上传、图片压缩等），PROD 仓库的代码较旧。

## Goals / Non-Goals

**Goals:**
- 合并为单一环境
- 使用 PROD 仓库作为唯一目标
- 简化部署流程
- 更新文档

**Non-Goals:**
- 不删除 DEV 仓库（保留备份）
- 不修改源码仓库结构

## Decisions

### Decision 1: 使用 PROD 仓库作为唯一环境

**理由**：
- PROD 仓库的 URL 更简洁（tyla-rita-brand-site）
- 用户已经熟悉这个地址
- GitHub Pages 已经配置好

### Decision 2: 将 DEV 代码推送到 PROD

**步骤**：
1. 将 DEV 仓库的 main 分支内容复制到 PROD 仓库
2. 推送到 PROD 的 gh-pages 分支
3. 验证网站和管理后台正常工作

### Decision 3: 简化管理后台

**修改**：
- 移除 DEV/PROD 环境切换功能
- 移除环境状态显示
- 简化部署配置（只有一个目标）

## Risks / Trade-offs

| 风险 | 缓解措施 |
|------|----------|
| PROD 仓库有旧配置 | 先备份 PROD 的 config.js |
| 用户习惯 DEV 地址 | 在 DEV 仓库添加重定向 |
| 管理后台功能减少 | 保留核心功能，移除环境切换 |
