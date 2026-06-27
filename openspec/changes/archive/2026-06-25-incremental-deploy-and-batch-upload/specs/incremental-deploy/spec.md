## ADDED Requirements

### Requirement: 增量部署保留其他文件
部署系统 SHALL 使用增量更新模式，只替换需要更新的文件，保留 gh-pages 上的其他所有文件。

#### Scenario: 部署时保留其他人的图片
- **WHEN** 用户 A 部署网站，gh-pages 上已有用户 B 上传的图片
- **THEN** 部署完成后，用户 B 的图片仍然存在，不会被删除

#### Scenario: 部署时保留其他配置文件
- **WHEN** gh-pages 上有 CNAME、README.md 等文件
- **THEN** 部署完成后，这些文件保持不变

#### Scenario: 只更新必要的目录
- **WHEN** 执行部署操作
- **THEN** 只更新 config.js、admin/、assets/ 目录，其他目录不动

### Requirement: 部署前显示变更摘要
系统 SHALL 在部署前向用户展示将要变更的文件列表。

#### Scenario: 显示变更文件列表
- **WHEN** 用户点击"一键发布"
- **THEN** 显示"将更新: config.js, admin/index.html, assets/images/xxx.jpg"的确认对话框

#### Scenario: 无变更时提示
- **WHEN** 配置未修改就点击发布
- **THEN** 显示"配置未变更，无需发布"提示
