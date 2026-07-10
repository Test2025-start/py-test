## 背景（Context）

`PROJECT_BLUEPRINT.md` 把本项目列为"事故高发区"，记录了 4 类真实生产事故。代码审计确认根因仍在：

- **PROD 配置文件名 bug**：`admin/app.py:48` 定义 `CONFIG_FILE_PROD = DATA_DIR / "current_config.json"`，但磁盘上 PROD 配置实际是 `current_config_prod.json`（2026-06-27 创建），`current_config.json` 不存在。`_load_config()`（139-146）在文件缺失时回退 `core.get_default_config()`。结果：PROD 读到 DEFAULT_CONFIG（"Your Brand" 覆盖 "LUXE Jewelry"），PROD 保存写到错误文件名永不被读。
- **强推 PROD**：`push_all.bat:32` 执行 `git push origin gh-pages --force`，而安全的非强推路径 `shared/deploy.py:134` 已存在却未被批处理使用。
- **文档漂移**：`ARCHITECTURE.md` 5 份拷贝（`.claude`/`.codebuddy`/`.cursor`/`.trae`/根）+ `PROJECT_BLUEPRINT.md` 3 份拷贝，彼此矛盾（ARCHITECTURE 说 PROD=`current_config.json`，BLUEPRINT 说 `current_config_prod.json`），且都与磁盘实际文件漂移。
- **既有 4 个变更**：`consolidate-to-single-env`（合并为单环境）、`staging-production-content-isolation`（完全隔离两环境，与前者方向冲突）、`env-switch-via-url`（加切换链接）、`fix-env-architecture-docs`（建文档+建 PROD 配置文件，但其提案仍用错误文件名 `current_config.json`）。没有一个修复代码 bug、加代码级护栏、或解决多份漂移。
- **静态部署路径裸奔（审查新增）**：独立 SPA（`template/admin/index.html`，部署到 GitHub Pages 的生产后台）经 `generateSite(deploy=true)` 直连 GitHub Contents API 发布（`template/admin/index.html:1153-1213`），**不经过** `shared/deploy.py`、注册表、确认门、diff、线上校验中任何一项；部署目标由操作者在 `localStorage` 手填，无 DEV/PROD 区分。这是真实生产发布主路径，Flask/CLI 路径仅本地用。

约束：纯静态站点 + Flask 后端 + 桌面 GUI 三入口；Windows 开发环境；既有 `shared/deploy.py` 已实现增量非强推部署；`unify-admin-spa` 变更已定义 `build_admin_spa.py` 的 `__ADMIN_ENV__` 注入需消费环境元数据。

## 目标 / 非目标（Goals / Non-Goals）

**目标：**
- 修复 PROD 配置文件名 bug，并通过环境注册表永久消灭此类文件名漂移。
- PROD 永不回退 DEFAULT_CONFIG--代码断言强制，不靠人工。
- 所有部署走单一入口，强制目标展示、部署前 diff、PROD 确认门、禁 force、部署后校验。
- 架构文档单一规范源 + 生成到各 skill 目录 + drift 检测。
- 与 `unify-admin-spa` 共用同一环境注册表。

**非目标：**
- **不决定"合并 vs 隔离"**：`consolidate-to-single-env` 与 `staging-production-content-isolation` 的方向之争留给团队；本变更对二者中立，无论选哪个护栏都适用。
- 不取代 `fix-env-architecture-docs`（它建文档）--本变更是让其文档不再漂移 + 补上代码 bug 与护栏。
- 不重写 admin SPA（那是 `unify-admin-spa` 的范围）。
- 不改变部署目标（仍 GitHub Pages）或认证模型。
- 不重构 `.deploy_config_*.json` 为 token-only（留作后续清理；本变更仅让代码从注册表读非密元数据）。

## 决策（Decisions）

### 决策 1：环境注册表为唯一权威
**选择：** 新增 `admin/_data/env_registry.json`，声明每个环境（dev/prod）的非密元数据：`config_file`、`repo_url`、`branch`、`output_dir`、`deploy_config_file`。代码（`app.py`、`shared/deploy.py`、`configurator`）从注册表读取，不硬编码。部署凭证（token）仍留在 `.deploy_config_*.json`，注册表仅按文件名引用。

**替代方案：**
- *扩展现有 `.deploy_config_*.json` 承载全部元数据。* 否决--把非密元数据与密钥混在一起，且每个环境一份文件，仍易漂移；注册表单文件更清晰。
- *环境变量驱动。* 否决--Windows 开发体验差，且无法被文档生成消费。

### 决策 2：PROD 配置文件名 = `current_config_prod.json`
**选择：** 修正 `app.py:48` 读 `current_config_prod.json`，与磁盘实际文件、与 `current_config_dev.json` 平行命名。`fix-env-architecture-docs` 提案中的 `current_config.json` 命名被否决（不平行、且与磁盘不符）。

**替代方案：**
- *保留 `current_config.json`，把磁盘文件重命名过去。* 否决--破坏 `_dev`/`_prod` 平行命名约定，未来更易混淆。

### 决策 3：PROD 缺失/损坏时 fail-loud
**选择：** `_load_config` 在 `env=prod` 且文件缺失或 JSON 损坏时抛显式异常并中止，不回退 DEFAULT_CONFIG。DEV 可保留宽松回退（开发体验）。

**替代方案：**
- *所有环境都 fail-loud。* 部分否决--DEV 严格回退会拖慢开发；仅 PROD 强制。
- *回退 + 告警日志。* 否决--告警易被忽略，正是当前事故成因。

### 决策 4：部署单一入口收口到 `shared/deploy.py`
**选择：** `shared/deploy.py` 暴露 `deploy(env, *, confirm)` 入口，封装：读注册表->展示目标->拉远程 config.live.js diff->（PROD）确认门->增量非强推推送->线上校验。`push_all.bat`、`sync_dev_to_prod.py`、管理后台"一键发布"全部改为调用它。

**替代方案：**
- *每个脚本各自实现护栏。* 否决--三处实现必然漂移，正是当前 `push_all.bat` 绕过 `shared/deploy.py` 的问题。
- *独立新模块 `shared/guardrails.py`。* 否决--`shared/deploy.py` 已有非强推增量逻辑，护栏应叠加在其上，避免两个部署模块。

### 决策 5：PROD 确认门为代码强制
**选择：** `deploy(env='prod')` 要求 `confirm=True` 且本次调用新鲜确认；CLI 交互式提示输入"yes"，或 `--yes` 显式标志（供 CI），但**默认无标志即中止**。审计日志记录确认与操作者。

**替代方案：**
- *仅文档铁律。* 否决--AI 已被证明会忽略文档规则；必须代码强制。
- *全局 `--i-know-this-is-prod` 环境变量。* 否决--易被长期保留导致形同虚设；每次新鲜确认更安全。

### 决策 6：禁用 force push，分叉时拉取合并
**选择：** 入口始终普通 `git push`；历史分叉时 `git pull --rebase` 后重试，冲突则中止报告，不自动强推。

**替代方案：**
- *保留 `--force` 但加确认。* 否决--`gh-pages` 强推会抹掉他人部署历史，确认也无法挽回；直接禁用。

### 决策 7：文档单一源 + 生成拷贝（非符号链接）
**选择：** `qrcode_landing/ARCHITECTURE.md` 与 `qrcode_landing/PROJECT_BLUEPRINT.md` 为规范源；`scripts/sync_docs.py` 将其复制到各 skill 目录（`.claude`/`.codebuddy`/`.cursor`/`.trae`），并从 `env_registry.json` 渲染环境对照表。`sync_docs.py --check` 做 drift 检测。

**替代方案：**
- *符号链接。* 否决--Windows 符号链接需开发者模式/管理员权限，跨工具不可靠。
- *各 skill 目录直接引用规范源路径。* 否决--各 AI 工具预期文档在自身 skill 目录内。

### 决策 8：文档环境对照表由注册表渲染
**选择：** 文档生成时，环境对照表从 `env_registry.json` 渲染，文档中不硬编码仓库 URL/分支/文件名。drift 检测对比文档与注册表。

**替代方案：**
- *文档手工维护对照表。* 否决--正是当前漂移成因。

### 决策 9：静态部署路径护栏（构建期 env 锁 + SPA 内检查）
**选择：** 独立 SPA 的部署函数（GitHub Contents API 直连）实现等价护栏。部署目标（`repo_url`/`branch`）由构建期注入的 `window.__ADMIN_ENV__`（从注册表渲染）锁定，操作者无法通过 localStorage/UI 改向；部署前拉取远程 `config.live.js` 做 diff 并展示；`env=prod` 时强制"即将发布到生产"显式确认；写入后回拉远程校验。该注入由本变更引入（在既有 `sync_dev_to_prod.py` 拷贝流程中注入），`unify-admin-spa` 后续将其并入 `build_admin_spa.py`。

**替代方案：**
- *引导静态部署走 Flask 中转。* 否决--生产环境无 Flask（仅本地运行），静态 SPA 部署到 GitHub Pages 后无后端可中转。
- *新增 serverless/GitHub Action 作部署网关。* 否决--引入额外基础设施与复杂度，偏离"纯静态"约束。
- *接受静态路径无法完全护栏，仅文档警告。* 否决--此路径正是生产发布主路径，裸奔风险不可接受。

### 决策 10：环境注册表 schema 校验
**选择：** `env_registry.json` 在加载时通过 schema 校验（每环境条目必含 `config_file`、`repo_url`、`branch`、`output_dir`、`deploy_config_file`）；校验失败阻断启动并报错，不回退内置默认注册表。注册表为新的单点故障，校验是其安全网。

**替代方案：**
- *信任注册表，无校验。* 否决--注册表损坏会导致两环境同时 fail-loud 停摆，需尽早发现。
- *内置默认注册表作回退。* 否决--回退会掩盖配置错误，违背 fail-loud 原则。

## 风险 / 权衡（Risks / Trade-offs）

- **[既有 4 变更方向冲突]** -> 本变更中立于"合并 vs 隔离"。若团队后续选 `consolidate-to-single-env`，注册表 prod 条目可移除或标记废弃，护栏仍可用；若选 `staging-production-content-isolation`，注册表扩展更多环境即可。
- **[修复文件名 bug 后，旧 `current_config.json`（若曾被误创建）需清理]** -> 实施时检查并迁移任何已存在的 `current_config.json` 内容到 `current_config_prod.json`，再删除前者；保留备份。
- **[`.deploy_config_*.json` 与注册表元数据重复]** -> 本变更不清理（非目标），但 drift 检测可加一条"部署配置文件中的 repo_url/branch 须与注册表一致"以防悄悄漂移。
- **[PROD fail-loud 可能阻塞紧急部署]** -> 缺失配置本就是事故状态，阻塞比静默覆盖安全；运维可临时创建配置恢复。
- **[文档生成脚本未运行导致 skill 目录过期]** -> drift 检测在 CI/`sync_dev_to_prod.py` 前运行，过期即失败。
- **[与 `unify-admin-spa` 的耦合]** -> 二者共用 `env_registry.json`：本变更先定义注册表，`unify-admin-spa` 的 `build_admin_spa.py` 后续消费它注入 `__ADMIN_ENV__`。实施顺序：本变更先落地注册表。
- **[确认门在 CI 中需 `--yes`]** -> 文档明确 `--yes` 仅用于受控 CI，且仍记录审计；避免成为日常 PROD 部署的捷径。
- **[独立 SPA 自再生与 build 脚本模型冲突]** -> SPA 部署时抓取自身 HTML 再上传（`template/admin/index.html:1192-1195`），即产物由 SPA 自我重写。本变更的构建期 env 注入需在自再生后仍存活（注入在 HTML 内，自再生抓取即保留）；`unify-admin-spa` 的"build 脚本生成产物 + drift 检测"模型需据此调整（drift 检测应对比自再生产物与源）。
- **[`.encryption_key` 机器本地导致 token 不可移植]** -> `.encryption_key` 被 gitignore，加密的 `.deploy_config_*.json` token 无法跨机器/开发者共享。注册表可共享但凭证不可；多开发者协作需另行约定密钥/凭证同步流程（见待决问题）。
- **[无 CI，`--yes` 易成人类捷径]** -> 仓库无 `.github/workflows`，决策 5 的 `--yes`（供 CI）无对应消费者；若人类习惯性加 `--yes` 则确认门失效。收紧：`--yes` 仅在 `QR_DEPLOY_CI=1` 环境变量存在时生效，否则忽略并要求交互确认。

## 迁移计划（Migration Plan）

1. **修 bug + 建注册表**：创建 `env_registry.json` + schema 校验；改 `app.py:48` 读 `current_config_prod.json` 并改 `_load_config`/`_save_config` 从注册表取路径；加 PROD fail-loud 断言；迁移任何已存在的 `current_config.json`；`generate_config.py` 改读注册表。
2. **部署入口护栏**：在 `shared/deploy.py` 增 `deploy(env, confirm)` 入口（目标展示、diff、确认门、非强推、线上校验）；`--yes` 受 `QR_DEPLOY_CI=1` 限制。
3. **收口调用方（Flask/CLI 路径）**：改 `push_all.bat`、`sync_dev_to_prod.py`、管理后台"一键发布"（Flask 路径）调用入口；移除 `--force`。
4. **静态部署路径护栏**：在独立 SPA `generateSite(deploy=true)` 注入构建期 env 锁（`window.__ADMIN_ENV__`）、部署前远程 diff、PROD 显式确认、部署后回拉校验；注入在既有拷贝流程中完成。
5. **文档单一源**：定 `qrcode_landing/` 下规范源；写 `sync_docs.py` 生成 + `--check` drift 检测（含 registry vs `.deploy_config_*.json` 元数据一致性）；从注册表渲染对照表。
6. **测试**：PROD 配置读取/缺失/损坏单测；注册表 schema 校验单测；部署护栏单测（Flask/CLI 未确认中止、force 被拒、分叉合并）；静态路径护栏单测（env 锁、diff、确认、校验）；文档 drift 单测。
7. **文档与脚本更新**：`CLAUDE.md`、`README.md`、`start_admin.bat`、`push_all.bat` 说明更新。

**回滚：** `git revert`。注册表可保留（无害）；`current_config_prod.json` 本就存在，回滚后 bug 复现但无数据丢失。

## 待决问题（Open Questions）

- **"合并 vs 隔离"方向**：本变更中立，但若团队已倾向一方，注册表结构可简化。需团队确认是否先定方向再实施。
- **`.deploy_config_*.json` 是否同步去重为 token-only**：建议作为本变更后的独立清理，避免扩大范围。
- **`sync_docs.py` 是否纳入 `push_all.bat`/CI**：建议纳入，确保 skill 目录文档始终新鲜。
- **DEV 是否也 fail-loud**：当前建议 DEV 保留宽松回退，确认是否可接受。
- **`--yes` 确认标志的使用边界**：是否限定仅特定 CI 上下文可用，还是任何调用都接受。
- **`.encryption_key` 跨机器共享**：是否改为派生自统一口令、或文档约定单机部署？影响多开发者协作。
- **独立 SPA 自再生与 `unify-admin-spa` 的协调**：自再生产物是否仍视为"生成产物"做 drift 检测，还是改为禁止自再生、强制走 build 脚本？需与 `unify-admin-spa` 对齐。
- **`QR_DEPLOY_CI=1` 边界是否足够**：是否足够防止人类滥用 `--yes`，还是改为完全移除 `--yes`、PROD 必须交互确认。
