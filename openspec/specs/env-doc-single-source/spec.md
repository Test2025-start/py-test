# env-doc-single-source Specification

## Purpose
TBD - created by archiving change env-safety-guardrails. Update Purpose after archive.
## Requirements
### Requirement: 架构文档单一规范源
`ARCHITECTURE.md` 与 `PROJECT_BLUEPRINT.md` SHALL 各自只保留一份手工维护的规范源（位于 `qrcode_landing/` 下）。其余 skill 目录（`.claude`/`.codebuddy`/`.cursor`/`.trae`）中的同名文件 MUST 为生成或符号链接产物，MUST NOT 被手工编辑。

#### Scenario: 开发者更新架构文档
- **WHEN** 开发者更改环境架构或仓库对应关系
- **THEN** 他们仅编辑 `qrcode_landing/` 下的规范源
- **AND** 不手工修改任何 skill 目录下的 `ARCHITECTURE.md` 或 `PROJECT_BLUEPRINT.md`

#### Scenario: skill 目录拷贝为生成产物
- **WHEN** 运行文档生成脚本
- **THEN** 各 skill 目录下的 `ARCHITECTURE.md`/`PROJECT_BLUEPRINT.md` 从规范源重新生成或建立链接
- **AND** 生成产物与规范源一致

### Requirement: 文档与注册表一致
架构文档中出现的环境元数据（仓库 URL、分支、配置文件名、输出目录）SHALL 来源于环境注册表（`env_registry.json`），MUST NOT 在文档中独立硬编码。

#### Scenario: 文档生成注入注册表数据
- **WHEN** 文档生成脚本运行
- **THEN** 文档中的环境对照表从 `env_registry.json` 渲染
- **AND** 文档与注册表不存在矛盾值

#### Scenario: 注册表更新后文档过期
- **WHEN** 注册表更新但文档未重新生成
- **THEN** drift 检测报告文档与注册表不一致
- **AND** 指明需重新生成文档

### Requirement: 文档 drift 检测
仓库 SHALL 包含一个文档 drift 检测命令，检测规范源与各 skill 目录拷贝之间的不一致，以及文档与注册表之间的不一致。

#### Scenario: skill 目录拷贝被手工编辑
- **WHEN** 某 skill 目录下的生成拷贝被手工修改且运行 drift 检测
- **THEN** 检测失败并点名被改文件
- **AND** 报告该文件应从规范源重新生成

#### Scenario: 规范源与拷贝漂移
- **WHEN** 规范源更新但拷贝未重新生成
- **THEN** drift 检测失败并指明哪些拷贝过期
- **AND** 提示运行生成脚本

#### Scenario: 文档与注册表矛盾
- **WHEN** 文档中的环境元数据与 `env_registry.json` 不一致
- **THEN** drift 检测失败并指明矛盾字段
- **AND** 指明应以注册表为准

