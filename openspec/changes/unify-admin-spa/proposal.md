## 为什么（Why）

管理后台 SPA 目前以**两种分化的变体、共四个文件**存在：

- `admin/static/index.html`（849 行）—— Flask 后端版，调用 `/api/*`，服务端认证。用于本地开发。
- `template/admin/index.html`（1402 行）—— 独立版，使用 `localStorage` + 直接调用 GitHub Contents API。
- `output/test_site/admin/index.html`（1402 行）—— 与 `template/admin/` **字节完全相同**的副本。
- `output_dev/admin/index.html` —— 独立版的 DEV 部署副本。

`template/` 与两个 `output*/` 副本会静默漂移（手工拷贝），而 Flask 版与独立版早已用不同的数据层重新实现了同一套 UI —— 两者之间的功能漂移不可避免且正在发生（近期提交 `8344039` 和 `dbf009c` 都动了"管理后台 SPA"）。现在修复，以免分化进一步扩大，也避免同步脚本（`scripts/sync_dev_to_prod.py`、`shared/deploy.py`、`shared/config_merge.py`）被扩展成去"掩盖"漂移而非消除漂移。

## 变更内容（What Changes）

- 确立 **`template/admin/index.html` 为管理后台 SPA 的唯一真源**。所有其他副本变为*生成产物*，而非手工维护的文件。
- 在 SPA 的 JS 中引入**后端适配器接口**：一个 `BackendAdapter` 契约，两个实现 —— `FlaskAdapter`（调用 `/api/*`）和 `GitHubAdapter`（调用 GitHub Contents API + `localStorage`）。激活哪个适配器在**运行时自动检测**（能连上 Flask 后端 → Flask；否则 → GitHub），因此一个 HTML 文件即可同时服务两种场景。
- 新增**构建脚本** `scripts/build_admin_spa.py`，从源文件生成每一份部署副本，注入各环境配置（DEV/PROD 仓库 URL、分支），写入 `output/test_site/admin/` 和 `output_dev/admin/`。
- Flask（`admin/app.py`）在 `/app` **直接服务源文件**，而非单独的 `admin/static/index.html`；现有 `/api/*` 契约对齐到 `FlaskAdapter` 接口。
- **BREAKING（破坏性变更）**：移除独立的 `admin/static/index.html` Flask 变体。任何 Flask 专属的标记/行为都必须通过适配器表达；`/api/*` 端点可能涉及轻微的重命名/签名变更以匹配适配器契约。
- 生成的 `output*/admin/index.html` 文件视为构建产物（每次部署前重新生成；仅在希望"从仓库直接部署"时才提交）。

## 能力（Capabilities）

### 新增能力
- `unified-admin-spa`: 管理后台 SPA 维护为单一源文件；所有部署副本（模板、DEV 输出、PROD 输出）由构建步骤产出，绝不手工编辑。
- `admin-backend-adapter`: 管理后台 SPA 通过可切换的适配器接口与后端通信，两个实现在运行时选择（本地开发用 Flask API，静态部署用 GitHub Contents API）。

### 修改的能力
<!-- openspec/specs/ 为空 —— 没有既有能力需要修改。 -->

## 影响（Impact）

- **代码**：
  - `template/admin/index.html` —— 重写为适配器模式（单一源）。
  - `admin/static/index.html` —— 移除（Flask 通过 `send_from_directory` 服务 `template/admin/`）。
  - `admin/app.py` —— `/app` 路由指向统一源；`/api/*` 端点对齐到 `FlaskAdapter` 契约。
  - 新增 `scripts/build_admin_spa.py` —— 生成 `output/test_site/admin/index.html` 和 `output_dev/admin/index.html`。
  - `output/test_site/admin/index.html`、`output_dev/admin/index.html` —— 变为生成产物。
  - `scripts/sync_dev_to_prod.py` —— 改为调用构建脚本，而非拷贝陈旧文件。
- **API**：Flask `/api/*` 契约对齐到适配器接口；可能有轻微端点重命名（在 design 中跟踪）。
- **依赖**：无新增 —— 仍是纯静态 HTML/CSS/JS，无前端框架。
- **部署**：部署前必须运行 `build_admin_spa.py`；`start_admin.bat`、`push_all.bat` 及部署文档需更新以反映构建步骤。
- **测试**：一个冒烟测试 —— 构建 SPA 并断言生成的 DEV/PROD 产物与源文件除预期的环境注入外完全一致。
