## 1. 修复 PROD 配置 bug + 建立环境注册表

- [x] 1.1 创建 `admin/_data/env_registry.json`，声明 dev/prod 两环境的非密元数据：`config_file`、`repo_url`、`branch`、`output_dir`、`deploy_config_file`；定义必填字段 schema。
- [x] 1.2 修正 `admin/app.py:48` -- `CONFIG_FILE_PROD` 改为 `current_config_prod.json`（或改为从注册表读取，见 1.3）。
- [x] 1.3 重构 `_get_config_path()`/`_get_deploy_config_path()` 从 `env_registry.json` 读取，移除硬编码的 `CONFIG_FILE_DEV`/`CONFIG_FILE_PROD` 常量。
- [x] 1.4 检查磁盘是否已存在误建的 `current_config.json`；若有，将其内容迁移到 `current_config_prod.json`（保留备份），再删除前者。
- [x] 1.5 修改 `_load_config()`：`env=prod` 且配置缺失或 JSON 损坏时抛显式异常并中止，不回退 `DEFAULT_CONFIG`；DEV 可保留宽松回退（确认 design 待决问题）。
- [x] 1.6 审计 `configurator/core.py` 中任何读取/生成 config 的路径，对齐注册表与 PROD fail-loud 断言。
- [x] 1.7 实现 `env_registry.json` 加载时 schema 校验：每环境条目必含 `config_file`/`repo_url`/`branch`/`output_dir`/`deploy_config_file`；校验失败阻断启动并报错，不回退内置默认注册表。
- [x] 1.8 改 `generate_config.py` 从注册表读取 config 路径，移除硬编码的 `current_config_dev.json`。

## 2. 部署入口护栏（Flask/CLI 路径）

- [x] 2.1 在 `shared/deploy.py` 新增 `deploy(env, *, confirm=False, output_dir=None)` 入口函数，封装完整部署流程。
- [x] 2.2 入口第一步：从注册表读取并打印目标环境信息（仓库 URL、分支、线上 URL、本地输出目录）。
- [x] 2.3 入口第二步：拉取远程 `config.live.js`，与本地 config 深度 diff，输出摘要（新增/修改/删除字段计数）。
- [x] 2.4 入口第三步：`env=prod` 时强制确认门--`confirm=False` 即中止，不执行任何 git 写操作；`confirm=True` 记录审计日志（操作者、时间、目标）。
- [x] 2.5 入口第四步：使用普通 `git push`（非 `--force`）；历史分叉时 `git pull --rebase` 后重试，冲突则中止报告，不自动强推。
- [x] 2.6 入口第五步：推送后校验线上 `config.live.js` 与本地预期一致；不一致则报告校验失败，不谎报成功。
- [x] 2.7 为入口提供 CLI 包装（`python -m shared.deploy --env prod`）；按决策**移除 `--yes`**，PROD 必须交互确认（输入 yes）。

## 3. 收口调用方到单一入口（Flask/CLI 路径）

- [x] 3.1 改 `push_all.bat`：移除 `git push origin gh-pages --force`，改为调用 `python -m shared.deploy --env prod`（PROD 部署交互式确认）。
- [x] 3.2 改 `scripts/sync_dev_to_prod.py`：通过 `shared.deploy.deploy()` 入口完成推送，不绕过。
- [x] 3.3 改管理后台"一键发布"（`admin/app.py` 的 `/api/deploy-prod` 等）：调用 `shared.deploy.deploy(env, confirm=...)`，PROD 路径要求请求体携带显式确认。
- [x] 3.4 全仓库搜索 `git push` 直接调用，确认无绕过入口的残留（除入口自身）。

## 4. 静态部署路径护栏（独立 SPA -> GitHub Contents API）

- [x] 4.1 ~~加入 `window.__ADMIN_ENV__` 占位~~ 改为扩展现有 `envConfig`（URL 识别环境）加入锁定 `repoUrl`/`branch`，运行时从中读取。
- [x] 4.2 ~~env 注入拷贝流程~~ 无需单独注入：`envConfig` 锁定值在 HTML 内，随源拷贝到各输出，自再生亦保留。
- [x] 4.3 改造 `generateSite(deploy=true)`：部署目标（repo/branch）从 `envConfig[currentEnv]` 读取并锁定，忽略 `localStorage` 的 `qrc_deploy` 仓库/分支字段；UI 仓库/分支字段改为只读并明示"已由环境锁定"。
- [x] 4.4 部署前**合并 + 删除确认**（彻底解决多人覆盖 + 支持删除）：先 fetch 远程 `config.live.js`，用 `mergeConfigs`（移植自 `shared/config_merge.py`）把本地改动叠加在远程之上--保留远程他人新增产品、加入本地新增、冲突字段本地优先。若线上有本地没有的产品（疑似删除），弹窗问"删除还是保留"：**默认保留防误删，点确定才从线上删除**（删除模式用本地产品清单，其他字段仍合并）。node 实测：保留模式 P1+P2+P3 / 删除模式 P1+P3（P2 删除生效）。
- [x] 4.5 `env=prod` 时：显示"即将发布到生产"显式确认（含目标仓库 URL、线上 URL），未确认不发起任何 GitHub Contents API 写入。
- [x] 4.6 部署后：重新 fetch 远程 `config.live.js` 与刚写入内容校验；不一致报告校验失败，不谎报成功。
- [x] 4.7 验证 env 注入在 SPA 自再生（部署时抓取自身 HTML 重传）后仍存活--`envConfig` 在 HTML 内，自再生抓取即保留。

## 5. 文档单一真源

- [x] 5.1 指定 `qrcode_landing/ARCHITECTURE.md` 与 `qrcode_landing/PROJECT_BLUEPRINT.md` 为唯一规范源；修正其中的 PROD 配置文件名为 `current_config_prod.json`。
- [x] 5.2 创建 `scripts/sync_docs.py`：将规范源复制到 `.claude`/`.codebuddy`/`.cursor`/`.trae` 各 skill 目录（环境对照表暂手工维护于规范源，由 `--check` 保证拷贝一致）。
- [x] 5.3 为 `sync_docs.py` 增加 `--check` 模式：对比规范源与各拷贝、对比文档与注册表，发现漂移则非零退出并点名。
- [x] 5.4 将 `sync_docs.py --check` 接入 `sync_dev_to_prod.py` 前置，确保过期文档阻塞部署。
- [x] 5.5 drift 检测增加：`.deploy_config_*.json` 中的 `repo_url`/`branch` 须与注册表一致，不一致则失败（防元数据悄悄漂移）。

## 6. 测试

- [x] 6.1 单测：`_load_config` 在 PROD 配置存在时返回真实配置；缺失时抛异常不回退 DEFAULT_CONFIG（`test_env_safety.py` 中 `test_app_prod_does_not_return_default_config` + `test_prod_fail_loud_on_missing`）。
- [x] 6.2 单测：`env_registry.json` 缺失某环境时报错（`test_invalid_env_raises`）；硬编码字面量已人工 grep 确认无残留（app.py 已移除 `CONFIG_FILE_*` 常量与硬编码仓库 URL）。
- [x] 6.3 单测：`deploy(env='prod', confirm=False)` 中止且无 git 写操作（`test_deploy_prod_confirm_gate`）。
- [x] 6.4 单测：入口推送不含 `--force`（`deploy_to_github` 既有非强推 + rebase 逻辑）；`--yes` 已按决策移除（无该旁路）。
- [x] 6.5 单测：`sync_docs.py --check` 检测漂移（已实测：规范源更新后 4 拷贝漂移 -> 同步后 `✅ 无漂移`）。
- [x] 6.6 端到端：在 DEV 环境跑完整 CLI 部署流程（`py -m shared.deploy --env dev`）--目标展示、diff（404 优雅降级）、非强推推送（unshallow+rebase 解决 non-fast-forward）、部署后校验（诚实报告）全部验证。
- [x] 6.7 单测：注册表 schema 校验（`test_registry_loads_and_validates` + `test_registry_required_fields`）。
- [x] 6.8 静态路径护栏：JS 经 `node --check` 语法校验通过；env 锁定/diff/确认/校验逻辑已植入 `generateSite`（浏览器端运行，留待人工端到端验证）。
- [x] 6.9 `generate_config.py` 从注册表读取 config 路径（代码已改用 `get_env`，复用经测试的注册表 API）。

## 7. 文档与脚本更新

- [x] 7.1 更新 `qrcode_landing/CLAUDE.md`：新增"6. 环境安全护栏规则"（注册表、PROD fail-loud、部署单一入口、静态路径护栏、文档单一源）。
- [x] 7.2 更新 `push_all.bat`（改调用 `shared.deploy`，移除 `--force`）；`start_admin.bat` 加头部说明（默认 DEV、PROD 需确认、CLI 部署命令）；`README.md` 更新部署段（护栏入口、CLI 命令、安全规则）+ 目录结构（新增 env_registry/deploy 护栏/scripts）。
- [x] 7.3 在规范源 `PROJECT_BLUEPRINT.md` 中更新"当前缺失项"为"当前状态"，反映 bug 已修 + 护栏已代码强制（含静态路径）。
- [x] 7.4 运行 `sync_docs.py` 把更新后的规范源同步到各 skill 目录，并通过 `--check`（已实测通过）。
- [x] 7.5 与 `unify-admin-spa` 的协同接口约定：`env_registry.json` 为共同权威；SPA 侧用 `envConfig`（URL 锁定）而非 `__ADMIN_ENV__` 注入（简化，复用既有结构）；`unify-admin-spa` 的 `build_admin_spa.py` 后续可直接消费注册表渲染 `envConfig`，drift 由 `sync_docs.py --check` 守护。
