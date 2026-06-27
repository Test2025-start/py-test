## Context

灰度和生产是两个独立的环境：
- 灰度：https://test2025-start.github.io/dev-tyla-rita-brand-site/admin/
- 生产：https://test2025-start.github.io/tyla-rita-brand-site/admin/

用户需要在两个环境之间切换。

## Goals / Non-Goals

**Goals:**
- 在管理后台显示当前环境标识
- 添加快捷链接跳转到另一个环境
- 显示当前环境的访问 URL

**Non-Goals:**
- 不需要复杂的环境切换机制
- 不需要共享配置

## Decisions

### Decision 1: 通过 URL 切换

**方式**：直接访问不同 URL 切换环境

**理由**：
- 简单直接
- 不需要额外的切换逻辑
- 每个环境完全独立

### Decision 2: 管理后台添加环境标识和链接

**修改**：
- 页面顶部显示当前环境标识（灰度/生产）
- 侧边栏添加"切换到另一个环境"链接
- 显示当前环境的访问 URL

**理由**：
- 用户清楚当前在哪个环境
- 快速跳转到另一个环境
- 方便分享 URL 给团队

## 实现方案

### 环境识别

管理后台通过 URL 自动识别当前环境：
- 包含 `dev-tyla-rita-brand-site` → 灰度环境
- 包含 `tyla-rita-brand-site` → 生产环境

### 环境标识

页面顶部显示：
- 灰度：🟢 灰度环境
- 生产：🔵 生产环境

### 切换链接

侧边栏添加：
- 灰度后台：🔗 切换到生产环境
- 生产后台：🔗 切换到灰度环境
