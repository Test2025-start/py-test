## ADDED Requirements

### Requirement: 灰度环境公开可访问
灰度环境 SHALL 通过公开 URL 访问，团队成员可在手机上测试。

#### Scenario: 灰度 URL 可访问
- **WHEN** 部署到灰度环境
- **THEN** 可通过 https://test2025-start.github.io/tyla-rita-brand-site/staging/ 访问

#### Scenario: 灰度管理后台可访问
- **WHEN** 部署到灰度环境
- **THEN** 可通过 https://test2025-start.github.io/tyla-rita-brand-site/staging/admin/ 访问管理后台

#### Scenario: 手机可访问灰度
- **WHEN** 团队成员在手机浏览器输入灰度 URL
- **THEN** 可正常访问和测试

### Requirement: 灰度环境独立配置
灰度环境 SHALL 有独立的配置，不影响生产环境。

#### Scenario: 灰度有独立 config.js
- **WHEN** 部署到灰度环境
- **THEN** 灰度使用独立的 config.js，不影响生产

#### Scenario: 灰度修改不影响生产
- **WHEN** 在灰度环境修改配置
- **THEN** 生产环境不受影响

### Requirement: 管理后台支持灰度部署
管理后台 SHALL 提供"部署到灰度"功能。

#### Scenario: 部署到灰度按钮
- **WHEN** 用户打开管理后台的"生成 & 部署"页面
- **THEN** 显示"📁 部署到灰度"按钮

#### Scenario: 部署到灰度成功
- **WHEN** 用户点击"📁 部署到灰度"
- **THEN** 网站部署到 staging 子目录，显示灰度 URL

### Requirement: 管理后台支持生产发布
管理后台 SHALL 提供"发布到生产"功能。

#### Scenario: 发布到生产按钮
- **WHEN** 用户打开管理后台的"生成 & 部署"页面
- **THEN** 显示"🚀 发布到生产"按钮

#### Scenario: 发布到生产需要确认
- **WHEN** 用户点击"🚀 发布到生产"
- **THEN** 系统显示确认对话框，防止误操作

#### Scenario: 发布到生产成功
- **WHEN** 用户确认发布
- **THEN** 网站从 staging 部署到生产目录

### Requirement: 灰度 URL 显示
管理后台 SHALL 显示灰度 URL，方便团队访问。

#### Scenario: 显示灰度链接
- **WHEN** 用户部署到灰度环境
- **THEN** 管理后台显示灰度 URL 和二维码
