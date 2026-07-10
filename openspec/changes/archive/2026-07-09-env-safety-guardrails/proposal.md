## 为什么（Why）

`PROJECT_BLUEPRINT.md` 把这个项目列为"事故高发区"，并记录了 4 类真实生产事故。代码审计确认其中最致命的一条**至今仍是活跃 bug**：

- `admin/app.py:48` 读取 PROD 配置文件 `current_config.json`，但磁盘上实际的 PROD 配置文件是 `current_config_prod.json`（2026-06-27 创建），`current_config.json` **根本不存在**。
- `_load_config()`（app.py:139-146）在文件不存在时回退到 `core.get_default_config()` -- 即 `DEFAULT_CONFIG`。
- 后果：任何 PROD 环境的配置读取都拿到默认值（"Your Brand"），而 PROD 的真实配置（"LUXE Jewelry"）被无视；PROD 保存则写到错误的文件名，永不被读到。**这正是蓝图"错误1：LUXE Jewelry 变成了 Your Brand"的根因，至今未修。**

此外确认：`push_all.bat:32` 仍 `git push origin gh-pages --force` 强推到 PROD（安全的 `shared/deploy.py` 非强推路径已存在却未被使用）；`ARCHITECTURE.md` 有 **5 份拷贝**（`.claude`/`.codebuddy`/`.cursor`/`.trae`/根）+ `PROJECT_BLUEPRINT.md` 有 **3 份拷贝**，且彼此矛盾（ARCHITECTURE 说 PROD = `current_config.json`，BLUEPRINT 说 `current_config_prod.json`），AI 按过时文档操作即出事故。

**审查另发现致命盲区**：独立 SPA（`template/admin/index.html`，部署到 GitHub Pages 的生产后台）经 `generateSite(deploy=true)` 直连 GitHub Contents API 发布（`template/admin/index.html:1153-1213`），**不经过** `shared/deploy.py`、注册表、确认门、diff、线上校验中任何一项；部署目标由操作者在 `localStorage` 手填、无 DEV/PROD 区分。这是真实生产发布主路径（Flask/CLI 仅本地用），目前裸奔。

现有 4 个变更（`consolidate-to-single-env`、`staging-production-content-isolation`、`env-switch-via-url`、`fix-env-architecture-docs`）都在定**环境架构方向**（且 `consolidate` 与 `isolation` 两个方向互相冲突），**没有一个**修复这个代码 bug、没有加代码级部署护栏、也没有解决多份文档漂移。本变更填这些空白，且**对"合并 vs 隔离"保持中立**--无论团队最终选哪个方向，护栏都适用。

## 变更内容（What Changes）

- **修复 PROD 配置文件名 bug**：`app.py:48` 改读 `current_config_prod.json`（与磁盘实际文件、与 `_dev` 命名平行）。
- **引入环境注册表（env registry）**：新增 `admin/_data/env_registry.json`，作为每个环境（dev/prod）的**唯一权威**声明：配置文件名、仓库 URL、分支、本地输出目录。代码从注册表读取，不再硬编码路径--彻底消灭文件名漂移。注册表加载时 schema 校验，损坏即阻断启动。
- **DEFAULT_CONFIG 防护断言**：`_load_config`/`_save_config` 在 `env=prod` 时拒绝返回或写入 `DEFAULT_CONFIG`；PROD 配置缺失时**显式报错**而非静默回退。
- **强制部署护栏（Flask/CLI 路径）**：`push_all.bat`、`scripts/sync_dev_to_prod.py`、管理后台"一键发布"（Flask）统一走 `shared/deploy.py` 单一入口，入口强制：显示目标仓库+URL+分支、部署前 config diff、PROD **代码级**确认门、禁用 `--force`、部署后线上校验。`--yes` 仅在 `QR_DEPLOY_CI=1` 存在时生效。
- **强制部署护栏（静态路径，审查新增）**：独立 SPA 经 GitHub Contents API 直连的生产发布路径不经过 Flask/`shared/deploy.py`，故在其 `generateSite(deploy=true)` 内实现等价护栏：构建期锁定部署目标（`window.__ADMIN_ENV__` 注入，操作者无法改向）、部署前与远程 `config.live.js` diff、PROD 显式确认门、部署后回拉校验。
- **文档单一真源**：`ARCHITECTURE.md` 与 `PROJECT_BLUEPRINT.md` 各保留一份规范源，其余拷贝改为生成；新增 drift 检测（含 registry vs `.deploy_config_*.json` 元数据一致性），AI 按过时文档操作前即可被发现。
- **环境标识贯穿**：每份生成产物（`config.live.js`、admin SPA）携带可见 env 戳，错环境一眼可辨（与 `unify-admin-spa` 的 `__ADMIN_ENV__` 注入共用同一注册表）。

## 能力（Capabilities）

### 新增能力
- `env-config-source-of-truth`: 环境配置的唯一权威来源（注册表 + schema 校验），代码不再硬编码路径；PROD 永不回退 DEFAULT_CONFIG；`generate_config.py` 等脚本亦从注册表读取。
- `deploy-guardrails`: 两条部署路径（Flask/CLI 经 `shared/deploy.py`、静态 SPA 经 GitHub API）均强制目标展示/锁定、部署前 diff、PROD 确认门、部署后校验；Flask/CLI 路径另禁 force。
- `env-doc-single-source`: 架构文档单一规范源 + 生成到各 skill 目录 + drift 检测（含 registry 与部署配置一致性）。

### 修改的能力
<!-- openspec/specs/ 为空 -- 没有既有能力。 -->

## 影响（Impact）

- **代码**：
  - `admin/app.py` -- 修复 `CONFIG_FILE_PROD` 文件名；`_load_config`/`_save_config` 改读注册表 + DEFAULT_CONFIG 断言；部署入口收口到 `shared/deploy.py`。
  - 新增 `admin/_data/env_registry.json` -- 环境权威声明 + schema 校验。
  - `shared/deploy.py` -- 增加护栏入口（确认门、diff、校验、`--yes` 受 `QR_DEPLOY_CI=1` 限制），成为 Flask/CLI 唯一部署路径。
  - `template/admin/index.html`（独立 SPA）-- `generateSite(deploy=true)` 增加构建期 env 锁、部署前 diff、PROD 确认、部署后校验；加入 `window.__ADMIN_ENV__` 占位。
  - `push_all.bat` -- 改为调用 `shared/deploy.py`，移除 `--force`。
  - `scripts/sync_dev_to_prod.py` -- 改为调用 `shared/deploy.py`；承担 SPA 构建期 env 注入。
  - `generate_config.py` -- 改读注册表，移除硬编码 `current_config_dev.json`。
  - `configurator/core.py` -- 若也读取/生成 config，对齐注册表与 DEFAULT_CONFIG 断言。
- **文档**：`ARCHITECTURE.md` × 5、`PROJECT_BLUEPRINT.md` × 3 收敛为单一源 + 生成；新增 drift 检测脚本。
- **与既有变更的关系**：本变更**不取代** `consolidate-to-single-env` / `staging-production-content-isolation`（方向之争留给团队）；**补充** `fix-env-architecture-docs`（它只建文档、不解决漂移、不修代码 bug）。**与 `unify-admin-spa` 协同**：其 `build_admin_spa.py` 的 `__ADMIN_ENV__` 注入消费本变更定义的注册表；独立 SPA 自再生行为（部署时自我重传）需二者协调。
- **部署**：`push_all.bat`/`sync_dev_to_prod.py` 行为变化（强推取消、PROD 需确认）；静态路径增加 env 锁与确认；需更新使用说明。
- **测试**：PROD 配置读取单测（文件存在/缺失/损坏）；注册表 schema 校验单测；部署护栏单测（Flask/CLI 未确认中止、force 被拒、`--yes` 受限；静态路径 env 锁/diff/确认/校验）；`generate_config` 注册表读取单测；文档 drift 单测。
