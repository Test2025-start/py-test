## 背景（Context）

管理后台 SPA 目前以两种分化变体存在，仅共享视觉设计：

- **Flask 变体**（`admin/static/index.html`，849 行）—— 由 Flask 在 `/app` 通过 `send_from_directory` 服务；调用 `/api/*` 端点；服务端 SHA-256 认证；图片上传经后端走 ImgBB。用于本地开发。
- **独立变体**（`template/admin/index.html`，1402 行）—— 纯静态；`localStorage` 工作状态（`qrc_*` 键）；用用户提供的 token 直接调用 GitHub Contents API。这是部署到 GitHub Pages 的版本。

独立变体被（手工 / 由 `sync_dev_to_prod.py`）拷贝到 `output/test_site/admin/index.html`（PROD）和 `output_dev/admin/index.html`（DEV）。两个输出副本与模板当前字节相同，但没有任何机制强制这一点 —— 它们会静默漂移。Flask 与独立两变体的功能早已分化（独立版是超集，1402 vs 849 行；Flask 版带有独立版没有或表达不同的用户管理/历史/回滚功能）。

约束：纯静态 HTML/CSS/JS（无框架 —— 见 `CLAUDE.md`）；单文件 SPA 约定（CSS/JS 内联）；`template/` 通过 PyInstaller `datas` 打包进桌面 exe；`admin/` 是独立的 Flask 子系统，不随 exe 发布。

## 目标 / 非目标（Goals / Non-Goals）

**目标：**
- 一个手工编辑的管理后台 SPA 源文件；所有其他副本均为生成。
- 一个 SPA 单文件在 Flask 与静态部署两种场景下无需改动即可运行，通过运行时选择的后端适配器实现。
- 源文件与生成产物之间的漂移在部署前被机械地检测。
- 无新运行时依赖；保留单文件 SPA 约定。

**非目标：**
- 用框架（React/Vue）重写 SPA。超出范围 —— 此处的价值是去重，而非换技术栈。
- 统一*主站*模板（`template/index.html`）—— 仅管理后台 SPA 在范围内。
- 更改部署目标（仍是 GitHub Pages）或认证模型（Flask 仍服务端 SHA-256，静态仍用 GitHub token）。
- 将 Flask `admin/` 子系统并入桌面 `configurator/` —— 二者保持独立。

## 决策（Decisions）

### 决策 1：`template/admin/index.html` 为唯一源
**选择：** 独立变体（1402 行）成为源，因为它是部署的超集且已位于 `template/` 下（已被 PyInstaller 打包）。Flask 变体删除；Flask 直接服务源文件。

**考虑过的替代方案：**
- *以 `admin/static/index.html`（Flask 变体）为源。* 否决 —— 它是更小/更简单的变体；采用它意味着要把 550 行独立版功能反向移植，方向错误。
- *新建 `src/admin/` 目录。* 否决 —— 增加路径 churn，破坏既有 `template/` 打包约定，且无收益。

### 决策 2：后端适配器 + 运行时自动检测
**选择：** 在 SPA 的 JS 中定义 `BackendAdapter` 接口。两个实现：`FlaskAdapter`（调用 `/api/*`）和 `GitHubAdapter`（GitHub Contents API + `localStorage`）。启动时通过探测 `/api/env/status` 选择激活的适配器；成功 → Flask，失败 → GitHub。选择在会话内缓存。

**接口契约**（两个适配器都必须实现的方法；由今日 `fetch` 调用的并集推导而来）：
`getEnvStatus()`、`login(user, pass)`、`logout()`、`getSession()`、`getConfig()`、`saveConfigSection(section, data)`、`uploadImage(file)`、`setProductImage(index, url)`、`generate(deploy)`、`deployProd(confirm, reason)`、`switchEnv(env)`、`getConfigHistory()`、`rollback(version)`、`listUsers()`/`addUser()`。

**考虑过的替代方案：**
- *构建期标志生成两个 HTML 文件。* 否决 —— 重新引入两个产物，违背单一源目标；漂移回归。
- *仅靠 URL 检测（不探测）。* 保留为**次要信号**（如 `*/github.io/*` 路径暗示静态），但探测是权威判定，因为 URL 启发式在自定义域名背后很脆弱。

### 决策 3：通过标记的环境注入行保留单文件 SPA
**选择：** CSS/JS 保持内联在单个 HTML 文件中。源中包含一行标记 `window.__ADMIN_ENV__ = /*@env*/null;`。构建脚本将 `/*@env*/null` 替换为目标环境的 JSON 字面量（仓库 URL、分支）。Flask 模式**不需要**注入 —— SPA 在运行时从 `/api/env/status` 获取环境 —— 因此 Flask 服务的源中占位符保持为 `null`。

**后果：** `index.html` 在源与 PROD/DEV 输出之间字节相同，仅除那一行标记行，这使漂移检测变得平凡（规范化该行后比较）。

**考虑过的替代方案：**
- *每个环境一个伴随的 `env.js` 文件。* 分离更干净，但破坏 `CLAUDE.md` 声明的单文件约定，并增加一个要打包/服务的文件。为遵循约定而否决。
- *Flask 用 Jinja 模板渲染。* 否决 —— 会使源变为非静态，破坏部署副本的纯静态不变量。

### 决策 4：Flask 通过 `send_from_directory` 服务源
**选择：** `admin/app.py` 的 `/app` 与 `/app/<path>` 路由指向 `template/admin/` 而非 `admin/static/`。`admin/static/` 目录删除。

**考虑过的替代方案：**
- *Flask 作为 Jinja 模板渲染并注入环境。* 否决 —— 见决策 3；运行时探测已为 Flask 模式提供环境，无需服务端渲染。

### 决策 5：生成产物提交入库；漂移检测强制新鲜
**选择：** `output*/admin/index.html` 保持提交状态（以便从仓库部署时无需在部署主机上运行构建）。一个漂移检测命令（由 `sync_dev_to_prod.py` 调用，也可独立运行）重新生成到临时缓冲区并与已提交文件 diff；不一致即 loudly 失败。

**考虑过的替代方案：**
- *gitignore 生成产物。* 否决 —— 既有部署流程会提交它们，且输出目录是独立 git 仓库（`output/test_site` 与 `output_dev` 推送到 GitHub Pages）。gitignore 会破坏该流程。

### 决策 6：同一变更中将 Flask `/api/*` 对齐到适配器契约
**选择：** 调整 Flask 端点（重命名/签名）以精确满足 `FlaskAdapter` 的方法，而非由适配器去掩盖不匹配。这就是 proposal 中标注的 **BREAKING** 变更。

**考虑过的替代方案：**
- *适配器掩盖端点不匹配。* 否决 —— 永久地把复杂度推给适配器并掩盖契约漂移；一次性修好端点更好。

## 风险 / 权衡（Risks / Trade-offs）

- **[两变体功能已分化]** → 统一前审计两变体。独立版是 UI 超集；Flask 专属功能（用户管理、配置历史/回滚）必须在接口中表达，`GitHubAdapter` 按功能对等要求优雅降级。
- **[Flask `/api/*` 契约变更在迁移中途破坏本地开发]** → 在同一提交中实现 `FlaskAdapter` 与端点对齐；提供回滚路径（git revert 恢复被删的 `admin/static/index.html` 与旧端点）。不涉及数据迁移 —— 磁盘上的配置文件不变。
- **[若 `template/admin/` 路径变更会破坏 PyInstaller 打包]** → `template/` 已是 `QRCodeLanding.spec` 的 `datas` 条目；变更后验证管理后台源在开发与冻结 exe 中均可达。`admin/` Flask 子系统不打包进 exe，故其路径变更是开发期 only。
- **[环境注入导致漂移检测误报]** → 检测仅规范化那一行标记的 `/*@env*/` 行，其余任何 diff 都是真实漂移。
- **[运行时探测给静态模式首屏增加延迟]** → 一次对 `/api/env/status` 的失败 `fetch`（捕获后 fall through）。可接受；会话内缓存。缓解：用短超时（如 1.5s）以免静态模式用户等待。
- **[独立版用户的 `localStorage` 键不能被破坏]** → `GitHubAdapter` 原样保留既有 `qrc_*` 键；由向后兼容存储要求覆盖。

## 迁移计划（Migration Plan）

1. **审计与移植**：diff 两变体；将独立版超集以围绕 `BackendAdapter` 接口重构的方式移植进 `template/admin/index.html`。Flask 专属功能通过 `FlaskAdapter` 表达；在 `GitHubAdapter` 中标记为不支持并显式降级。
2. **构建脚本**：实现 `scripts/build_admin_spa.py`（环境注入 + 写入两个输出目录；`--env` 标志；确定性）。
3. **Flask 接线**：将 `/app` 路由重指向 `template/admin/`；删除 `admin/static/`。
4. **端点对齐**：调整 `/api/*` 以满足 `FlaskAdapter`；更新 `admin/app.py`。
5. **同步集成**：`sync_dev_to_prod.py` 在推送前调用 `build_admin_spa.py` 再执行漂移检测。
6. **漂移检测**：新增 `scripts/check_admin_spa_drift.py`（或构建脚本的 `--check` 模式）。
7. **文档与 bat 文件**：更新 `start_admin.bat`、`push_all.bat`、`ARCHITECTURE.md`、`CLAUDE.md`、`README.md` 以反映构建步骤与被移除的 `admin/static/`。
8. **验证**：本地运行 Flask（适配器选 FlaskAdapter）；打开部署的静态产物（适配器选 GitHubAdapter）；确认 `qrc_*` localStorage 存活；确认生成产物通过漂移检测。

**回滚：** `git revert` 该变更。生成产物可重现，故无数据丢失；`admin/static/index.html` 从历史中恢复。

## 待决问题（Open Questions）

- **提交生成产物？** 建议：是（决策 5）。与部署流程负责人确认是否仍希望"从仓库部署无需构建步骤"。
- **静态模式下的用户管理：** `GitHubAdapter` 是否被期望管理用户，还是用户管理在设计上仅 Flask？大概率仅 Flask；`GitHubAdapter` 返回"此模式不支持" —— 确认可否接受。
- **静态模式下的历史/回滚：** 独立变体目前把 `qrc_logs` 存在 localStorage。`GitHubAdapter.getConfigHistory()` 应否呈现这些，还是服务端历史仅 Flask？实现时决定。
- **Flask 探测超时：** 建议 1.5s；在慢连接上确认静态 fallback 前可否接受。
