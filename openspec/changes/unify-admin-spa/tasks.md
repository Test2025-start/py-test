## 1. 审计与接口设计

- [ ] 1.1 将 `admin/static/index.html`（Flask 变体）与 `template/admin/index.html`（独立变体）做 diff；记录双向功能缺口（Flask 专属：用户管理、历史/回滚；独立专属：GitHub Contents API、`qrc_*` localStorage）。
- [ ] 1.2 编目两变体中每一个 `fetch` 调用，并映射到对应的 `BackendAdapter` 方法（按 design.md 的接口契约）。
- [ ] 1.3 在源中写 `BackendAdapter` 接口的 JS 桩：带文档注释的契约，列出每个方法及其返回形状，含 `getEnvStatus()` 探测方法。

## 2. 统一源 SPA

- [ ] 2.1 以 `template/admin/index.html`（独立版超集）为基础；将其内联 JS 重构为只调用 `BackendAdapter` 方法 —— 从 UI 代码中移除直接的 `fetch('/api/...')` 与 `fetch('https://api.github.com/...')`。
- [ ] 2.2 将 Flask 专属 UI 功能（用户管理面板、配置历史/回滚视图）移植进源，接到适配器方法（使其在两种模式下都渲染，不支持处降级）。
- [ ] 2.3 在源中加入标记的环境注入行 `window.__ADMIN_ENV__ = /*@env*/null;`；确保无其他环境相关字面量硬编码残留。
- [ ] 2.4 验证源在直接加载时（无 Flask 后端 → GitHubAdapter 路径）仍与今日独立变体渲染一致。

## 3. 实现适配器

- [ ] 3.1 基于既有独立版逻辑实现 `GitHubAdapter`：`localStorage`（`qrc_*` 键原样）、GitHub Contents API PUT、token 认证。保留向后兼容的存储键。
- [ ] 3.2 基于 `/api/*` 契约实现 `FlaskAdapter`（登录/会话、配置分区、上传、生成、部署 PROD、环境切换、历史/回滚、用户）。
- [ ] 3.3 实现运行时自动检测：启动时以 1.5s 超时探测 `/api/env/status`；成功 → `FlaskAdapter`，失败 → `GitHubAdapter`；会话内缓存选择；允许 reload 时强制重新检测。
- [ ] 3.4 为适配器无法满足的操作实现优雅的"此模式不支持"结果（如静态模式下的用户管理）；向用户呈现清晰提示。

## 4. 构建脚本

- [ ] 4.1 创建 `scripts/build_admin_spa.py`：读取 `template/admin/index.html`，将 `/*@env*/null` 替换为目标环境的 JSON（仓库 URL、分支），写入 `output/test_site/admin/index.html`（PROD）与 `output_dev/admin/index.html`（DEV）。
- [ ] 4.2 支持 `--env dev|prod`（单环境）与默认（两者）；从 `admin/_data/deploy/.deploy_config_*.json` 读取环境配置。
- [ ] 4.3 确保确定性输出（输入不变时多次运行字节相同）。
- [ ] 4.4 新增 `--check` 模式（或独立的 `scripts/check_admin_spa_drift.py`），重新生成到临时缓冲区并与已提交产物 diff；漂移时非零退出并给出清晰信息。

## 5. Flask 接线与端点对齐

- [ ] 5.1 将 `admin/app.py` 的 `/app` 与 `/app/<path>` 路由通过 `send_from_directory` 重指向 `template/admin/`。
- [ ] 5.2 删除 `admin/static/index.html`（若 `admin/static/` 因此为空则一并删除目录）。
- [ ] 5.3 将 `/api/*` 端点对齐到精确满足 `FlaskAdapter` 方法（按接口契约的重命名/签名）；同一变更中同步更新两端。
- [ ] 5.4 验证 `/api/env/status` 返回探测所期望的形状（用于适配器选择 + Flask 模式的环境信息）。

## 6. 同步集成

- [ ] 6.1 更新 `scripts/sync_dev_to_prod.py`，在提交/推送前调用 `build_admin_spa.py`；若构建或漂移检测失败则中止推送。
- [ ] 6.2 更新 `push_all.bat`（及任何部署批处理文件）以运行构建步骤。

## 7. 文档与约定

- [ ] 7.1 更新 `qrcode_landing/CLAUDE.md`：声明单一源规则、构建步骤，以及 `output*/admin/index.html` 为生成（勿手工编辑）。
- [ ] 7.2 更新 `qrcode_landing/ARCHITECTURE.md`：反映移除的 `admin/static/`、Flask 从 `template/admin/` 服务、以及构建管线。
- [ ] 7.3 更新 `qrcode_landing/README.md` 与 `start_admin.bat`（若它们引用 `admin/static/` 或假定预构建的 SPA）。
- [ ] 7.4 验证 `configurator/QRCodeLanding.spec` 仍将 `template/`（含管理后台源）打包进桌面 exe；必要时调整 `datas`。

## 8. 验证

- [ ] 8.1 本地 Flask 模式：运行 `python -m admin`，打开 `/app`，确认适配器自动选 `FlaskAdapter` 且所有管理操作可用（登录、配置保存、上传、生成、部署、历史/回滚、用户）。
- [ ] 8.2 静态模式：直接打开 `output/test_site/admin/index.html`（无 Flask），确认适配器自动选 `GitHubAdapter`，既有 `qrc_*` localStorage 无需迁移即可加载，且经 GitHub API 的配置保存/部署可用。
- [ ] 8.3 连续两次运行 `build_admin_spa.py`（无变更）；确认输出字节相同（确定性）。
- [ ] 8.4 在干净树上运行漂移检测：通过。手工编辑某生成文件：确认以正确信息失败。
- [ ] 8.5 在测试环境端到端运行 `sync_dev_to_prod.py`；确认产物重新生成且推送成功。
