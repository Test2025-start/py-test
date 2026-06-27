## Why

当前项目有两套环境（DEV + PROD），导致：
1. **配置混乱** — DEV 和 PROD 的配置不同步，经常覆盖错误
2. **部署混乱** — 不知道该部署到哪个仓库
3. **维护困难** — 修改代码需要同步两个仓库
4. **用户困惑** — 不知道该访问哪个地址

**决策**：合并为一套环境，使用 PROD 仓库（tyla-rita-brand-site）作为唯一环境。

## What Changes

- 将 DEV 仓库（dev-tyla-rita-brand-site）的最新代码推送到 PROD 仓库（tyla-rita-brand-site）
- 删除 DEV 仓库（或不再使用）
- 简化部署流程：只有一个目标仓库
- 更新架构文档
- 更新管理后台的环境切换逻辑（移除 DEV/PROD 切换）

## Capabilities

### New Capabilities
- `single-env-consolidation`: 合并为单一环境，消除 DEV/PROD 混乱

### Modified Capabilities

## Impact

- **PROD 仓库** — 接收 DEV 的最新代码
- **DEV 仓库** — 不再使用
- **管理后台** — 移除环境切换功能
- **部署流程** — 简化为单一目标
- **架构文档** — 更新为单一环境
