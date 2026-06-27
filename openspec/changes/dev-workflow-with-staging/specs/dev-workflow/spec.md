## ADDED Requirements

### Requirement: 本地开发环境
项目 SHALL 支持本地开发环境，不影响线上。

#### Scenario: 本地启动管理后台
- **WHEN** 开发者运行 `python -m admin`
- **THEN** 管理后台在 http://localhost:5000/app 启动

#### Scenario: 本地配置不影响线上
- **WHEN** 开发者在本地修改配置
- **THEN** 线上环境不受影响

### Requirement: 预览环境
项目 SHALL 支持预览环境，用于测试新功能。

#### Scenario: 部署到预览环境
- **WHEN** 用户点击"📁 部署到预览"
- **THEN** 网站部署到 staging 分支，可通过预览 URL 访问

#### Scenario: 预览环境不影响生产
- **WHEN** 在预览环境测试新功能
- **THEN** 生产环境不受影响

#### Scenario: 预览 URL 可访问
- **WHEN** 部署到预览环境
- **THEN** 可通过 https://test2025-start.github.io/tyla-rita-brand-site/staging/ 访问

### Requirement: 生产发布
项目 SHALL 支持生产发布，测试通过后才发布到线上。

#### Scenario: 从预览发布到生产
- **WHEN** 预览环境测试通过，用户点击"🚀 发布到线上"
- **THEN** 网站从 staging 分支部署到 gh-pages 分支

#### Scenario: 生产发布需要确认
- **WHEN** 用户点击"🚀 发布到线上"
- **THEN** 系统显示确认对话框，防止误操作

### Requirement: 管理后台部署按钮
管理后台 SHALL 提供两个独立的部署按钮。

#### Scenario: 预览部署按钮
- **WHEN** 用户打开管理后台的"生成 & 部署"页面
- **THEN** 显示"📁 部署到预览"按钮

#### Scenario: 生产发布按钮
- **WHEN** 用户打开管理后台的"生成 & 部署"页面
- **THEN** 显示"🚀 发布到线上"按钮
