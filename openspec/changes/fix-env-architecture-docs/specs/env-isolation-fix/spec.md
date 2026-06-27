## ADDED Requirements

### Requirement: PROD 配置文件独立
PROD 环境 SHALL 有独立的配置文件，不依赖 DEV 配置。

#### Scenario: PROD 有独立配置文件
- **WHEN** 检查 PROD 环境的配置文件
- **THEN** 存在 `current_config.json` 和 `.deploy_config_prod.json`

#### Scenario: PROD 配置指向正确的仓库
- **WHEN** 检查 PROD 部署配置
- **THEN** `repo_url` 指向 `tyla-rita-brand-site.git`，`branch` 为 `gh-pages`

### Requirement: 部署目标验证
部署系统 SHALL 验证目标仓库 URL，防止部署到错误仓库。

#### Scenario: 部署前验证仓库 URL
- **WHEN** 执行部署操作
- **THEN** 系统检查目标仓库 URL 是否与当前环境匹配

#### Scenario: 防止 DEV 配置部署到 PROD
- **WHEN** 在 DEV 环境执行部署
- **THEN** 只能部署到 DEV 仓库，不能部署到 PROD 仓库

### Requirement: admin/ 目录清洁
部署到 GitHub Pages 的 admin/ 目录 SHALL 只包含前端文件。

#### Scenario: 不部署后端文件
- **WHEN** 部署 admin/ 目录
- **THEN** 不包含 `deploy.py`、`config_merge.py` 等后端文件

#### Scenario: 只部署 index.html
- **WHEN** 部署 admin/ 目录
- **THEN** 只包含 `index.html` 前端 SPA 文件

### Requirement: config.js 内容完整性
PROD 的 config.js SHALL 包含完整的产品数据和正确的 URL。

#### Scenario: config.js 不为空
- **WHEN** 访问 PROD 的 config.js
- **THEN** 返回完整的 JSON 配置，不为空文件

#### Scenario: siteQR URL 指向 PROD
- **WHEN** 检查 PROD config.js 的 siteQR.url
- **THEN** 值为 `https://test2025-start.github.io/tyla-rita-brand-site/`
