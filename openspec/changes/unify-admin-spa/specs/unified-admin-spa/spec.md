## ADDED Requirements

### Requirement: 管理后台 SPA 的单一真源
管理后台 SPA SHALL 仅维护一份手工编辑的源文件 `template/admin/index.html`。所有其他副本（`admin/static/index.html`、`output/test_site/admin/index.html`、`output_dev/admin/index.html`）SHALL 为生成产物，且 MUST NOT 被手工编辑。

#### Scenario: 开发者编辑管理后台 UI
- **WHEN** 开发者更改管理后台 SPA 的标记、样式或行为
- **THEN** 他们仅编辑 `template/admin/index.html`
- **AND** 仓库中无其他 `admin/index.html` 文件被手工修改

#### Scenario: Flask 直接服务源
- **WHEN** Flask 管理后台后端在 `/app` 服务该 SPA
- **THEN** 它服务 `template/admin/index.html`（而非单独的 `admin/static/index.html`）
- **AND** 磁盘上不存在 Flask 专属的 SPA 副本

### Requirement: 构建脚本生成部署产物
构建脚本 `scripts/build_admin_spa.py` SHALL 从单一源生成每一份部署用的管理后台 SPA 副本。它 MUST 在一次调用中同时产出 DEV 输出（`output_dev/admin/index.html`）与 PROD 输出（`output/test_site/admin/index.html`）。

#### Scenario: 构建所有环境
- **WHEN** 开发者运行 `python scripts/build_admin_spa.py`（无参数）
- **THEN** `output_dev/admin/index.html` 与 `output/test_site/admin/index.html` 均从 `template/admin/index.html` 重新生成
- **AND** 每份输出反映其目标环境注入的配置（仓库 URL、分支）

#### Scenario: 构建单一环境
- **WHEN** 开发者运行 `python scripts/build_admin_spa.py --env dev`（或 `--env prod`）
- **THEN** 仅重新生成对应的输出文件
- **AND** 另一输出文件保持不变

### Requirement: 生成产物可重现
对不变的源与不变的环境配置，构建脚本 SHALL 在多次运行中产出字节相同的输出（确定性）。生成产物 MUST 仅通过显式声明的环境注入与源不同。

#### Scenario: 重复构建稳定
- **WHEN** `build_admin_spa.py` 在源与配置无变更时连续运行两次
- **THEN** 两次生成的 `output*/admin/index.html` 文件字节相同

#### Scenario: 生成的 PROD 产物与源仅注入不同
- **WHEN** PROD 产物与源相比较
- **THEN** 唯一差异是声明的环境注入（PROD 仓库 URL 与分支）
- **AND** 不存在任何附带的标记、样式或逻辑分歧

### Requirement: 漂移检测
仓库 SHALL 包含一个检测生成文件被手工编辑的检查，以便在部署前捕获源与产物之间的漂移。

#### Scenario: 生成文件被手工编辑
- **WHEN** 某生成的 `output*/admin/index.html` 被手工修改且运行漂移检测
- **THEN** 检测失败并点名漂移的文件
- **AND** 它报告该文件必须通过 `build_admin_spa.py` 重新生成而非手工编辑

### Requirement: 部署管线调用构建
部署/同步流程（`scripts/sync_dev_to_prod.py` 及任何部署批处理脚本）SHALL 在推送前调用 `build_admin_spa.py`，以确保部署产物始终新鲜。

#### Scenario: 部署前同步
- **WHEN** `sync_dev_to_prod.py` 运行
- **THEN** 它调用 `build_admin_spa.py` 重新生成产物
- **AND** 仅在构建成功后才继续提交/推送
