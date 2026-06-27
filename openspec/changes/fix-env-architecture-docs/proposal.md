## Why

DEV 和 PROD 两套环境的架构关系混乱，导致：
1. **配置交叉污染** — PROD 管理后台显示了 DEV 的产品分类（项链、戒指等），而 PROD 网站显示的是默认分类（全部、新品上市、热销推荐等）
2. **部署目标混乱** — 我（AI）多次把 DEV 的代码部署到 PROD 仓库，或把 PROD 的配置部署到 DEV 仓库
3. **文档缺失** — 没有清晰的文档说明 DEV/PROD 的对应关系（仓库、分支、URL、本地目录）
4. **PROD 配置文件缺失** — `current_config.json` 和 `.deploy_config_prod.json` 不存在，PROD 从未独立配置过

## What Changes

- 创建完整的架构文档，清晰标明 DEV/PROD 的对应关系
- 检查并修复代码中的环境隔离问题
- 验证两个环境的部署状态，确保配置正确
- 创建 PROD 独立的配置文件

## Capabilities

### New Capabilities
- `env-architecture-docs`: 完整的 DEV/PROD 环境架构文档，包含仓库、分支、URL、本地目录的对应关系
- `env-isolation-fix`: 修复代码中的环境隔离问题，确保 DEV 和 PROD 配置独立

### Modified Capabilities

## Impact

- `openspec/changes/fix-env-architecture-docs/` — 新增架构文档
- `qrcode_landing/CLAUDE.md` — 更新开发规则，增加环境隔离规范
- `qrcode_landing/admin/_data/` — 创建 PROD 配置文件
- 两个 GitHub 仓库 — 验证并修正部署内容
