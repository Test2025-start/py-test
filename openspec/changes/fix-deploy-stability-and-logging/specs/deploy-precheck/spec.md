## ADDED Requirements

### Requirement: 部署前配置文件大小校验

前端部署前 SHALL 检查 `config.live.js` 内容大小，超过 512KB 时阻止部署并显示明确的错误指引。

#### Scenario: 配置文件超过 512KB

- **WHEN** 用户点击"生成 & 部署"按钮
- **AND** 生成的 `config.live.js` 内容大小超过 512KB（524288 字符）
- **THEN** 部署流程中止，不发起任何 GitHub API 请求
- **AND** 状态区域显示错误消息，包含当前文件大小和建议操作（启用 ImgBB 或减少图片）
- **AND** 前端将失败记录上报到后端 `/api/deploy-log`

#### Scenario: 配置文件未超过 512KB

- **WHEN** 用户点击"生成 & 部署"按钮
- **AND** 生成的 `config.live.js` 内容大小不超过 512KB
- **THEN** 部署流程正常继续执行

### Requirement: 部署前 Token 和仓库校验

前端部署前 SHALL 验证 GitHub Token 和仓库 URL 已配置，未配置时阻止部署。

#### Scenario: Token 未配置

- **WHEN** 用户点击"生成 & 部署"按钮
- **AND** `deployToken` 为空
- **THEN** 部署流程中止
- **AND** 显示错误消息"请先配置 GitHub Token"

#### Scenario: 仓库 URL 格式错误

- **WHEN** 用户点击"生成 & 部署"按钮
- **AND** `deployRepo` 不匹配 `github.com/{owner}/{repo}` 格式
- **THEN** 部署流程中止
- **AND** 显示错误消息"仓库 URL 格式错误"
