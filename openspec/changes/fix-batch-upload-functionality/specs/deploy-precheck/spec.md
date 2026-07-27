## ADDED Requirements

### Requirement: 部署前配置文件大小预检
系统 SHALL 在部署前检查配置文件大小，超过阈值时阻止部署并显示明确的错误提示。

#### Scenario: 配置文件大小在合理范围内
- **WHEN** 用户点击"部署"按钮
- **AND** 配置文件大小小于 500KB
- **THEN** 系统正常执行部署流程

#### Scenario: 配置文件超过阈值
- **WHEN** 用户点击"部署"按钮
- **AND** 配置文件大小大于 500KB
- **THEN** 系统阻止部署
- **AND** 显示错误提示"配置文件过大（当前大小），请检查是否包含 base64 图片"
- **AND** 提供建议"建议配置 ImgBB API Key 使用 CDN 图片链接"

#### Scenario: 配置文件包含大量 base64 图片
- **WHEN** 配置文件中包含超过 10 个 base64 图片
- **THEN** 系统显示警告"检测到 X 个 base64 图片，可能导致部署失败"
- **AND** 提供建议"建议使用 ImgBB CDN 服务"

### Requirement: 部署进度实时反馈
系统 SHALL 在部署过程中提供实时进度反馈，避免界面看起来卡死。

#### Scenario: 部署开始
- **WHEN** 用户确认部署
- **THEN** 系统显示"正在部署..."提示
- **AND** 禁用部署按钮防止重复点击

#### Scenario: 部署进行中
- **WHEN** 部署过程正在执行（上传配置文件、生成静态文件等）
- **THEN** 系统显示当前步骤的进度信息
- **AND** 保持界面响应（不阻塞主线程）

#### Scenario: 部署成功
- **WHEN** 部署过程完成
- **THEN** 系统显示"部署成功"提示
- **AND** 提供网站访问链接
- **AND** 恢复部署按钮状态

#### Scenario: 部署失败
- **WHEN** 部署过程中发生错误
- **THEN** 系统显示具体的错误信息
- **AND** 提供错误原因和建议解决方案
- **AND** 恢复部署按钮状态允许重试

### Requirement: 部署错误详细提示
系统 SHALL 在部署失败时提供详细的错误信息，帮助用户理解问题并解决。

#### Scenario: GitHub API 认证失败
- **WHEN** 部署时 GitHub Token 无效或过期
- **THEN** 系统显示"GitHub 认证失败，请检查 Token 是否有效"
- **AND** 提供获取新 Token 的链接

#### Scenario: GitHub 仓库权限不足
- **WHEN** 部署时 GitHub Token 没有仓库写入权限
- **THEN** 系统显示"权限不足，请确保 Token 有 repository 权限"
- **AND** 提供权限配置说明

#### Scenario: 网络连接失败
- **WHEN** 部署时无法连接到 GitHub
- **THEN** 系统显示"网络连接失败，请检查网络设置"
- **AND** 提供重试按钮

#### Scenario: 配置文件格式错误
- **WHEN** 部署时配置文件 JSON 格式错误
- **THEN** 系统显示"配置文件格式错误"
- **AND** 显示具体的错误位置和信息
- **AND** 提供修复建议
