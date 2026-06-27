## ADDED Requirements

### Requirement: 配置深度合并
部署时 SHALL 自动合并远程配置和本地配置，保留双方的修改。

#### Scenario: 合并图片字段
- **WHEN** 远程 config.js 有图片 URL，本地也有图片 URL
- **THEN** 保留两个 URL，以数组形式存储（用户可在前端选择使用哪个）

#### Scenario: 合并文本字段
- **WHEN** 远程和本地都有品牌名称
- **THEN** 使用本地的修改（当前用户优先）

#### Scenario: 合并产品数组
- **WHEN** 远程有 3 个产品，本地有 2 个产品
- **THEN** 合并后有 5 个产品（去重：按名称判断）

#### Scenario: 合并联系方式
- **WHEN** 远程启用了 WhatsApp，本地启用了微信
- **THEN** 两个都启用

### Requirement: 冲突检测与提示
系统 SHALL 在检测到可能的冲突时提示用户。

#### Scenario: 检测到配置冲突
- **WHEN** 远程配置在用户编辑后被修改
- **THEN** 显示"检测到远程配置已更新，是否覆盖？"的确认对话框

#### Scenario: 显示差异对比
- **WHEN** 用户选择"查看详情"
- **THEN** 显示远程和本地配置的差异对比表格
