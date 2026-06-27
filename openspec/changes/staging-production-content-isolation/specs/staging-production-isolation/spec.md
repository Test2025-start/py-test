## ADDED Requirements

### Requirement: 灰度和生产环境独立配置
灰度和生产环境 SHALL 有独立的配置文件和资源，互不干扰。

#### Scenario: 灰度有独立 config.js
- **WHEN** 在灰度环境修改配置
- **THEN** 生产环境的 config.js 不受影响

#### Scenario: 生产有独立 config.js
- **WHEN** 在生产环境修改配置
- **THEN** 灰度环境的 config.js 不受影响

#### Scenario: 独立的图片资源
- **WHEN** 在灰度环境上传图片
- **THEN** 生产环境的 assets/ 不受影响

#### Scenario: 独立的管理后台
- **WHEN** 访问灰度管理后台
- **THEN** 只能管理灰度环境的配置

### Requirement: 代码部署从灰度到生产
代码部署 SHALL 只同步代码文件，不同步内容配置。

#### Scenario: 部署时保留生产 config.js
- **WHEN** 从灰度发布到生产
- **THEN** 生产的 config.js 保持不变

#### Scenario: 部署时保留生产 assets
- **WHEN** 从灰度发布到生产
- **THEN** 生产的 assets/ 目录保持不变

#### Scenario: 只同步代码文件
- **WHEN** 从灰度发布到生产
- **THEN** 只同步 index.html、admin/index.html、css/、js/ 等代码文件

### Requirement: 发布前必须灰度验证
发布到生产前 SHALL 检查是否已部署到灰度并验证。

#### Scenario: 检查灰度部署状态
- **WHEN** 用户点击"🚀 发布到生产"
- **THEN** 系统检查是否已部署到灰度

#### Scenario: 未灰度验证时阻止发布
- **WHEN** 未部署到灰度就尝试发布到生产
- **THEN** 系统显示错误提示，阻止发布

#### Scenario: 灰度验证后允许发布
- **WHEN** 已部署到灰度且验证通过
- **THEN** 允许发布到生产

### Requirement: 管理后台显示环境状态
管理后台 SHALL 显示当前管理的环境状态。

#### Scenario: 显示当前环境
- **WHEN** 用户打开管理后台
- **THEN** 显示当前是灰度环境还是生产环境

#### Scenario: 显示灰度 URL
- **WHEN** 用户在灰度管理后台
- **THEN** 显示灰度访问 URL 和二维码

#### Scenario: 显示生产 URL
- **WHEN** 用户在生产管理后台
- **THEN** 显示生产访问 URL
