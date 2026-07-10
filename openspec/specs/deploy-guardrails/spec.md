# deploy-guardrails Specification

## Purpose
TBD - created by archiving change env-safety-guardrails. Update Purpose after archive.
## Requirements
### Requirement: 单一部署入口
所有部署路径（`push_all.bat`、`scripts/sync_dev_to_prod.py`、管理后台"一键发布"）SHALL 统一调用 `shared/deploy.py` 的部署入口，MUST NOT 绕过它直接执行 `git push`。

#### Scenario: 批处理脚本部署
- **WHEN** 用户运行 `push_all.bat`
- **THEN** 它调用 `shared/deploy.py` 入口
- **AND** 不直接执行 `git push origin gh-pages --force`

#### Scenario: 同步脚本部署
- **WHEN** `scripts/sync_dev_to_prod.py` 运行
- **THEN** 它通过 `shared/deploy.py` 入口完成推送
- **AND** 不绕过入口自行 git 操作

### Requirement: 部署前展示目标
部署入口在执行任何写操作前 SHALL 向调用者展示目标环境信息：仓库 URL、分支、线上 URL、本地输出目录。

#### Scenario: 展示 PROD 部署目标
- **WHEN** 部署目标为 PROD
- **THEN** 入口输出目标仓库 `tyla-rita-brand-site`、分支 `gh-pages`、线上 URL 与本地 `output/test_site/`
- **AND** 在展示后才进入确认/执行流程

### Requirement: 部署前配置 diff
部署入口 SHALL 在推送前对比本地配置与远程 `config.live.js`，并向调用者展示差异摘要。无差异时仍允许部署（仅刷新代码）。

#### Scenario: 本地与远程配置有差异
- **WHEN** 本地 config 与远程 `config.live.js` 存在字段差异
- **THEN** 入口展示 diff 摘要（新增/修改/删除字段计数）
- **AND** 对 PROD 目标，要求确认后才继续

#### Scenario: 本地与远程配置一致
- **WHEN** 本地 config 与远程完全一致
- **THEN** 入口报告"无配置差异"
- **AND** 允许继续部署（如仅代码变更）

### Requirement: PROD 代码级确认门
对 `env=prod` 的部署，入口 MUST 在代码层强制等待显式确认；未确认则中止。确认 MUST 为本次操作的新确认，MAY NOT 复用历史确认。

#### Scenario: PROD 未确认
- **WHEN** 部署目标为 PROD 且未收到显式确认
- **THEN** 入口中止部署
- **AND** 不执行任何 git 写操作或远程推送

#### Scenario: PROD 显式确认
- **WHEN** 部署目标为 PROD 且收到本次操作的显式确认
- **THEN** 入口继续执行部署
- **AND** 在审计日志记录确认与操作者

### Requirement: 禁用 force push
部署入口 SHALL 使用普通 `git push`（非 `--force`）推送到远程分支，保留远程历史。`--force` 推送到 PROD `gh-pages` 分支 MUST 被入口拒绝。

#### Scenario: 部署到 gh-pages
- **WHEN** 入口推送 PROD 部署到 `gh-pages` 分支
- **THEN** 它使用普通 `git push`
- **AND** 命令中不含 `--force`

#### Scenario: 历史分叉
- **WHEN** 本地与远程历史分叉
- **THEN** 入口拉取并合并/rebase 而非强推
- **AND** 如合并冲突则中止并报告，不自动强推

### Requirement: 部署后线上校验
部署入口 SHALL 在推送完成后校验线上 `config.live.js` 与本地预期一致，并向调用者报告校验结果。

#### Scenario: 部署后线上一致
- **WHEN** 推送完成且线上 `config.live.js` 与本地一致
- **THEN** 入口报告部署成功
- **AND** 返回线上 URL 供人工查看

#### Scenario: 部署后线上不一致
- **WHEN** 推送完成但线上 `config.live.js` 与本地不一致（如 CDN 缓存或推送失败）
- **THEN** 入口报告校验失败并指明差异
- **AND** 不谎报成功

### Requirement: 静态部署路径护栏
独立 SPA 的部署函数（经 GitHub Contents API 直连，即 `GitHubAdapter.deploy`）SHALL 实现与 Flask/CLI 入口等价的护栏：构建期锁定的部署目标、部署前与远程 `config.live.js` 的 diff、PROD 显式确认门、部署后回拉校验。该路径 MUST NOT 仅凭 `localStorage` 中的配置即覆盖远程 `config.live.js`。

#### Scenario: 部署前与远程 diff
- **WHEN** SPA 部署函数被触发
- **THEN** 它先拉取远程 `config.live.js`，与本地 `currentConfig` 做差异对比
- **AND** 向操作者展示 diff 摘要后再继续

#### Scenario: PROD 显式确认门
- **WHEN** SPA 构建期 env 为 `prod` 且操作者触发部署
- **THEN** SPA 显示明确的"即将发布到生产"确认（含目标仓库 URL 与线上 URL）
- **AND** 未确认则不发起任何 GitHub Contents API 写入

#### Scenario: 部署后回拉校验
- **WHEN** SPA 完成 `config.live.js` 写入
- **THEN** 它重新拉取远程 `config.live.js` 并与刚写入的内容校验
- **AND** 不一致则报告校验失败，不谎报成功

### Requirement: 部署目标构建期锁定
独立 SPA 的部署目标（`repo_url`、`branch`）SHALL 来自构建期注入的 `window.__ADMIN_ENV__`（由环境注册表渲染）。操作者 MUST NOT 能通过 `localStorage` 或 UI 输入覆盖当前 SPA 构建对应的部署目标。

#### Scenario: PROD SPA 只能部署到 PROD 仓库
- **WHEN** 一份 env=prod 的 SPA 构建执行部署
- **THEN** 其部署目标锁定为注册表中 prod 条目的 `repo_url` 与 `branch`
- **AND** `localStorage` 中的 `qrc_deploy` 仓库/分支字段被忽略或只读

#### Scenario: 操作者无法改向到其他仓库
- **WHEN** 操作者在 PROD SPA 的部署设置 UI 中修改仓库 URL
- **THEN** 该修改不影响实际部署目标
- **AND** UI 明示目标已由构建锁定

