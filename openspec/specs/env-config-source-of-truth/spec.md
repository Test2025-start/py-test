# env-config-source-of-truth Specification

## Purpose
TBD - created by archiving change env-safety-guardrails. Update Purpose after archive.
## Requirements
### Requirement: 环境注册表为唯一权威来源
系统 SHALL 通过单一环境注册表（`admin/_data/env_registry.json`）声明每个环境（dev/prod）的元数据：配置文件名、GitHub 仓库 URL、部署分支、本地输出目录。所有读取环境元数据的代码 MUST 从注册表读取，MUST NOT 硬编码这些值。

#### Scenario: 代码读取 PROD 配置路径
- **WHEN** 代码需要 PROD 环境的配置文件路径
- **THEN** 它从环境注册表查询 `prod` 的 `config_file` 字段
- **AND** 不出现硬编码的 `current_config.json` 或 `current_config_prod.json` 字面量

#### Scenario: 注册表缺失某环境
- **WHEN** 注册表中不存在被请求的环境条目
- **THEN** 系统显式报错并指明缺失的环境
- **AND** 不静默回退到任何默认环境

### Requirement: PROD 配置文件名与磁盘一致
PROD 环境的配置文件名 SHALL 为 `current_config_prod.json`（与既有 `current_config_dev.json` 平行命名）。`admin/app.py` 中 `CONFIG_FILE_PROD` 的定义 MUST 与磁盘上实际存在的文件一致。

#### Scenario: 读取 PROD 配置
- **WHEN** 系统在 PROD 环境读取配置
- **THEN** 它打开 `admin/_data/current_config_prod.json`
- **AND** 该文件存在于磁盘上（而非 `current_config.json`）

#### Scenario: 保存 PROD 配置
- **WHEN** 系统在 PROD 环境保存配置
- **THEN** 它写入 `current_config_prod.json`
- **AND** 随后的读取能返回刚保存的值

### Requirement: PROD 永不回退 DEFAULT_CONFIG
当 `env=prod` 且 PROD 配置文件缺失或不可读时，系统 MUST 抛出显式错误并中止操作，MUST NOT 回退到 `DEFAULT_CONFIG` 或任何默认值。此规则 SHALL 通过代码断言强制，不依赖人工遵守。

#### Scenario: PROD 配置文件缺失
- **WHEN** 系统在 PROD 环境加载配置但 `current_config_prod.json` 不存在
- **THEN** 系统抛出显式错误，指明 PROD 配置缺失
- **AND** 不返回 `DEFAULT_CONFIG`
- **AND** 不触发任何部署或覆盖操作

#### Scenario: PROD 配置文件损坏
- **WHEN** PROD 配置文件存在但 JSON 解析失败
- **THEN** 系统抛出显式错误并指明文件路径
- **AND** 不回退到默认值，不覆盖损坏文件

### Requirement: 注册表覆盖部署所需全部属性
环境注册表 SHALL 为每个环境提供部署所需的全部属性：`config_file`、`repo_url`、`branch`、`output_dir`、`deploy_config_file`。部署流程 MUST 全部从注册表取值。

#### Scenario: 部署读取目标仓库
- **WHEN** 部署流程需要目标仓库 URL 与分支
- **THEN** 它从注册表对应环境条目读取 `repo_url` 与 `branch`
- **AND** 不从散落的硬编码或环境变量取值

### Requirement: 环境注册表 schema 校验
环境注册表 SHALL 在加载时通过 schema 校验（每个环境条目必含 `config_file`、`repo_url`、`branch`、`output_dir`、`deploy_config_file`）。校验失败 MUST 阻断启动并给出明确错误，MUST NOT 静默使用空值或默认值继续。

#### Scenario: 注册表缺少必填字段
- **WHEN** 注册表中某环境条目缺少 `repo_url` 字段
- **THEN** 系统启动/加载时显式报错并指明缺失字段
- **AND** 不进入任何部署或配置操作

#### Scenario: 注册表 JSON 损坏
- **WHEN** `env_registry.json` 解析失败
- **THEN** 系统显式报错并指明文件路径
- **AND** 不回退到任何内置默认注册表

### Requirement: 配置生成器从注册表读取
`generate_config.py` 及任何读取环境配置的脚本 SHALL 从环境注册表读取配置文件路径，MUST NOT 硬编码 `current_config_dev.json` 等文件名。

#### Scenario: generate_config 生成 PROD
- **WHEN** `generate_config.py` 以 PROD 环境运行
- **THEN** 它从注册表读取 prod 的 `config_file` 路径
- **AND** 不出现硬编码的 `current_config_dev.json` 字面量

