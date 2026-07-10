## ADDED Requirements

### Requirement: 后端适配器接口
管理后台 SPA SHALL 仅通过 `BackendAdapter` 接口与后端通信。该接口 MUST 暴露 SPA 所需的全部操作（认证/会话、配置读写、图片上传、生成、部署、环境切换、历史/回滚、用户管理）。适配器实现之外的 SPA 代码 MAY NOT 直接对后端端点调用 `fetch`。

#### Scenario: SPA 代码仅使用接口
- **WHEN** 管理后台 SPA 读写数据
- **THEN** 它调用激活的 `BackendAdapter` 实例上的方法
- **AND** 适配器实现之外不出现任何 `fetch('/api/...')` 或 `fetch('https://api.github.com/...')` 调用

### Requirement: 运行时适配器选择
SPA SHALL 在运行时通过自动检测可用后端来选择激活的适配器。在常规情形下，选择 MUST 不依赖构建标志或手工切换。

#### Scenario: Flask 后端可用
- **WHEN** SPA 加载且 Flask 后端可达（如对 `/api/env/status` 的探测成功）
- **THEN** 激活 `FlaskAdapter`
- **AND** 所有后端调用走 `/api/*` 端点

#### Scenario: 无 Flask 后端（静态部署）
- **WHEN** SPA 加载且 Flask 探测失败
- **THEN** 激活 `GitHubAdapter`
- **AND** 所有后端调用使用 GitHub Contents API，凭证取自 `localStorage`

#### Scenario: 选择按会话缓存
- **WHEN** 当前页面会话已选定适配器
- **THEN** SPA 不会在每次后端调用时重新探测
- **AND** 可通过显式 reload 强制重新检测

### Requirement: FlaskAdapter 实现
`FlaskAdapter` SHALL 基于 Flask `/api/*` 契约实现适配器接口。`admin/app.py` 中的 Flask 端点 MUST 满足该接口的每一个方法。

#### Scenario: 经 Flask 的配置往返
- **WHEN** SPA 通过 `FlaskAdapter` 保存配置
- **THEN** 配置由 Flask 在服务端持久化
- **AND** 随后的读取返回已保存的值

#### Scenario: 经 Flask 的图片上传
- **WHEN** SPA 通过 `FlaskAdapter` 上传图片
- **THEN** Flask 的 `/api/upload`（或 ImgBB 降级）返回一个 SPA 可在配置中引用的 URL

### Requirement: GitHubAdapter 实现
`GitHubAdapter` SHALL 基于 GitHub Contents API 实现适配器接口，使用 `localStorage` 作为工作状态并将已提交的更改推送到仓库。它 MUST 保留既有独立变体的行为（基于 token 的认证、`qrc_*` localStorage 键）。

#### Scenario: 配置保存到 localStorage 并推送
- **WHEN** SPA 通过 `GitHubAdapter` 保存配置
- **THEN** 配置写入 `localStorage` 的 `qrc_config` 键
- **AND** 部署时，配置经 GitHub Contents API 推送到仓库的 `config.js`

#### Scenario: 向后兼容的存储键
- **WHEN** 统一 SPA 在此前运行过旧独立 SPA 的静态部署中加载
- **THEN** 它读取既有 `qrc_*` localStorage 键且无数据丢失
- **AND** 用户无需任何迁移步骤

### Requirement: 跨适配器功能对等
`FlaskAdapter` 与 `GitHubAdapter` SHALL 支持同一套接口操作。当某操作在一种模式下根本不可用（如静态模式下的服务端用户管理）时，该适配器 MUST 优雅降级并给出清晰提示，而非静默失败。

#### Scenario: 当前模式不支持的操作
- **WHEN** SPA 调用一个激活适配器无法满足的操作
- **THEN** 适配器返回结构化的"此模式不支持"结果
- **AND** SPA 向用户显示清晰说明该限制的提示

#### Scenario: 无静默功能缺口
- **WHEN** 某功能被加入一个适配器
- **THEN** 接口被更新，且另一适配器要么实现它、要么显式声明不支持
- **AND** 缺失的实现于启动时暴露，而非由用户在运行时发现
