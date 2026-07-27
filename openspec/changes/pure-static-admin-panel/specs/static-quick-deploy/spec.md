## ADDED Requirements

### Requirement: 纯前端快速部署

系统 SHALL 提供纯前端快速部署能力，直接从浏览器调用 GitHub Content API 更新 `config.live.js` 文件，无需任何后端服务中转。

#### Scenario: 快速部署成功
- **WHEN** 用户在管理后台点击「⚡ 快速更新配置」按钮并确认
- **THEN** 系统直接调用 GitHub Content API 上传 `config.live.js` 到目标仓库分支，配置秒级生效，不依赖任何后端 API

#### Scenario: 未配置 GitHub Token
- **WHEN** 用户点击快速部署但未在部署设置中填入 GitHub Token
- **THEN** 系统显示「❌ 请先配置 GitHub 仓库和 Token」错误提示，不发起任何网络请求

#### Scenario: 配置文件过大
- **WHEN** 生成的 `config.live.js` 内容超过 512KB
- **THEN** 系统阻止部署并显示错误提示，告知用户有 N 张图片为 base64 内联，需上传至 ImgBB CDN

### Requirement: 配置合并防覆盖

快速部署 SHALL 在上传前拉取远程 `config.live.js`，与本地配置合并，防止多人协作时覆盖他人改动。

#### Scenario: 远程有本地没有的产品
- **WHEN** 远程配置包含本地没有的产品
- **THEN** 系统弹出确认框，列出远程独有产品名称，用户可选择「删除」或「保留」（默认保留）

#### Scenario: 无法获取远程配置
- **WHEN** 拉取远程 `config.live.js` 失败（网络错误或首次部署）
- **THEN** 系统按本地配置部署，并在确认提示中标注「无法获取远程，按本地配置部署」

### Requirement: PROD 环境确认门

快速部署 SHALL 对生产环境执行显式确认门，展示目标仓库、分支、品牌、产品数等信息后要求用户确认。

#### Scenario: PROD 环境快速部署
- **WHEN** 当前环境为 PROD 且用户点击快速部署
- **THEN** 确认框显示「⚠️ 生产环境（PROD）」标识，用户必须点击确认才能继续

#### Scenario: DEV 环境快速部署
- **WHEN** 当前环境为 DEV 且用户点击快速部署
- **THEN** 确认框显示「灰度环境」标识，用户确认后继续

### Requirement: 部署后校验提示

快速部署 SHALL 在上传完成后提供带时间戳的网站访问链接，帮助用户绕过 CDN 缓存验证部署结果。

#### Scenario: 部署成功后验证
- **WHEN** `config.live.js` 上传成功
- **THEN** 状态区显示「✅ 配置更新成功！」并提供 `?t=时间戳` 的网站链接供用户立即查看

### Requirement: 静态管理后台公网可访问

管理后台 SHALL 可部署为纯静态文件到 GitHub Pages `/admin/` 路径，用户通过浏览器直接访问，无需本地运行任何服务。

#### Scenario: 手机访问管理后台
- **WHEN** 用户在手机浏览器打开 `https://xxx.github.io/xxx/admin/`
- **THEN** 管理后台正常加载，用户可登录、修改配置、快速部署，全程无需本地后端

#### Scenario: 环境自动识别
- **WHEN** 用户访问 `/dev-tyla-rita-brand-site/admin/` 或 `/tyla-rita-brand-site/admin/`
- **THEN** 系统通过 URL 自动识别为 DEV 或 PROD 环境，锁定部署目标
