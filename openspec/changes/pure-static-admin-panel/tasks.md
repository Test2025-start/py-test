## 1. 提取公共部署配置准备逻辑

- [ ] 1.1 从 `generateSite()` 中提取远程配置拉取 + 合并逻辑为独立函数 `prepareDeployConfig()`，返回 `{ mergedConfig, diffMsg }`
- [ ] 1.2 确保 `prepareDeployConfig()` 包含：远程 `config.live.js` 拉取、远程独有产品检测与保留/删除选择、`mergeConfigs()` 合并、diff 摘要生成
- [ ] 1.3 验证 `generateSite()` 改用 `prepareDeployConfig()` 后行为不变

## 2. 改造 `quickDeploy()` 为纯前端实现

- [ ] 2.1 移除 `quickDeploy()` 中对 `/api/quick-deploy` 后端 API 的 `fetch` 调用
- [ ] 2.2 在 `quickDeploy()` 中调用 `prepareDeployConfig()` 获取合并后的配置
- [ ] 2.3 生成 `config.live.js` 内容（`window.SITE_CONFIG = {...}`），复用 `generateSite()` 中的版本号生成逻辑
- [ ] 2.4 添加配置大小预检（512KB 限制），超限时报错并提示 base64 图片数量
- [ ] 2.5 调用 `uploadFile()` 直接上传 `config.live.js` 到 GitHub Content API
- [ ] 2.6 上传成功后显示带时间戳的网站访问链接（`?t=Date.now()`），提示用户验证
- [ ] 2.7 保留 PROD 确认门：环境识别 + 目标展示 + 显式确认

## 3. 同步静态文件

- [ ] 3.1 将修改后的 `template/admin/index.html` 复制到 `admin/static/index.html`
- [ ] 3.2 确保两个文件内容一致

## 4. 部署静态管理后台到 GitHub Pages

- [ ] 4.1 将管理后台 HTML 上传到 PROD 仓库的 `/admin/index.html` 路径
- [ ] 4.2 将管理后台 HTML 上传到 DEV 仓库的 `/admin/index.html` 路径
- [ ] 4.3 验证 `https://test2025-start.github.io/tyla-rita-brand-site/admin/` 可正常访问
- [ ] 4.4 验证 `https://test2025-start.github.io/dev-tyla-rita-brand-site/admin/` 可正常访问

## 5. 端到端验证

- [ ] 5.1 在浏览器中访问静态管理后台，登录并修改产品配置
- [ ] 5.2 点击「⚡ 快速更新配置」，确认配置秒级生效
- [ ] 5.3 在手机浏览器中访问管理后台，验证完整流程（登录 -> 修改 -> 快速部署 -> 网站验证）
- [ ] 5.4 验证 PROD 确认门正常工作
- [ ] 5.5 验证配置大小预检（base64 图片超限时正确报错）
