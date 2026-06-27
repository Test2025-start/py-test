## ADDED Requirements

### Requirement: 单一环境架构
项目 SHALL 只有一个环境，不再区分 DEV 和 PROD。

#### Scenario: 只有一个网站地址
- **WHEN** 用户访问网站
- **THEN** 只有一个地址：https://test2025-start.github.io/tyla-rita-brand-site/

#### Scenario: 只有一个管理后台地址
- **WHEN** 用户访问管理后台
- **THEN** 只有一个地址：https://test2025-start.github.io/tyla-rita-brand-site/admin/

#### Scenario: 只有一个 GitHub 仓库
- **WHEN** 部署网站
- **THEN** 只推送到 tyla-rita-brand-site.git 的 gh-pages 分支

### Requirement: 管理后台无环境切换
管理后台 SHALL 不再有 DEV/PROD 环境切换功能。

#### Scenario: 无环境切换按钮
- **WHEN** 用户打开管理后台
- **THEN** 侧边栏不显示"切换到 DEV/PROD"按钮

#### Scenario: 无环境状态显示
- **WHEN** 用户打开管理后台
- **THEN** 不显示当前环境状态（DEV/PROD）

### Requirement: 部署配置简化
部署配置 SHALL 只有一个目标仓库。

#### Scenario: 只有一个部署配置
- **WHEN** 检查部署配置文件
- **THEN** 只有一个配置文件，指向 tyla-rita-brand-site.git

#### Scenario: 一键发布直接推送到 PROD
- **WHEN** 用户点击"一键发布到线上"
- **THEN** 直接推送到 tyla-rita-brand-site.git 的 gh-pages 分支

### Requirement: 文档完整性
项目 SHALL 包含完整的单一环境架构文档。

#### Scenario: ARCHITECTURE.md 描述单一环境
- **WHEN** 开发者阅读架构文档
- **THEN** 文档描述单一环境架构，不提及 DEV/PROD 区分
