## ADDED Requirements

### Requirement: 后端日志文件持久化

后端 Flask 应用 SHALL 将日志写入文件，不再仅依赖控制台输出。

#### Scenario: 后端启动时创建日志文件

- **WHEN** Flask 应用启动
- **THEN** 在 `admin/_data/logs/` 目录下创建 `admin.log` 文件
- **AND** 日志使用 `RotatingFileHandler`，单文件最大 1MB，保留 5 个备份

#### Scenario: 后端部署失败时写入日志

- **WHEN** 后端 `deploy_to_github()` 执行过程中发生错误（git push 失败、rebase 冲突等）
- **THEN** 错误详情（包括 stderr 输出）写入 `admin/_data/logs/deploy.log`
- **AND** 审计日志 `audit.log` 也记录失败动作（action="deploy_fail"）

### Requirement: 前端部署日志上报 API

后端 SHALL 提供 `POST /api/deploy-log` 端点接收前端部署日志。

#### Scenario: 前端部署成功后上报

- **WHEN** 前端 SPA 部署成功
- **THEN** 前端调用 `POST /api/deploy-log`，body 包含 `{ status: "success", env, version, config_size, timestamp }`
- **AND** 后端将日志写入 `admin/_data/logs/deploy.log`

#### Scenario: 前端部署失败后上报

- **WHEN** 前端 SPA 部署失败
- **THEN** 前端调用 `POST /api/deploy-log`，body 包含 `{ status: "fail", env, error_msg, config_size, timestamp }`
- **AND** 后端将日志写入 `admin/_data/logs/deploy.log`

#### Scenario: 后端未运行时上报静默失败

- **WHEN** 前端尝试调用 `/api/deploy-log`
- **AND** 后端服务不可达（连接拒绝或超时）
- **THEN** 前端静默忽略上报失败，不影响部署流程本身
- **AND** 前端本地 localStorage 日志仍正常记录

### Requirement: 前端部署错误详情显示

前端部署失败时 SHALL 显示具体错误信息，包括 HTTP 状态码和 GitHub API 返回的 message。

#### Scenario: GitHub API 返回 413 错误

- **WHEN** `uploadFile()` 收到 HTTP 413 响应
- **THEN** 错误消息包含"文件过大"提示
- **AND** 同时显示 GitHub 返回的具体 message 内容

#### Scenario: 上传超时

- **WHEN** `uploadFile()` 超时
- **THEN** 错误消息包含"上传超时"提示
- **AND** 同时显示当前文件大小和建议（启用 ImgBB 或减少图片数量）

### Requirement: ImgBB 未配置警告

批量上传图片时，如果未配置 ImgBB API Key，SHALL 显示警告提示。

#### Scenario: 未配置 ImgBB Key 时显示批量上传区域

- **WHEN** 用户进入产品管理页面
- **AND** `imgbbKey` 为空
- **THEN** 批量上传区域顶部显示黄色警告条
- **AND** 警告内容包含："未配置 ImgBB API Key，图片将以 base64 存储，可能导致部署失败"
- **AND** 警告中包含引导用户去"生成 & 部署"页面配置 Key 的文字

#### Scenario: 已配置 ImgBB Key 时不显示警告

- **WHEN** 用户进入产品管理页面
- **AND** `imgbbKey` 不为空
- **THEN** 批量上传区域正常显示，无警告条
