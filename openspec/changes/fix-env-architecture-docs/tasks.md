## 1. 架构文档

- [ ] 1.1 创建 `ARCHITECTURE.md` 文档，包含 DEV/PROD 完整对应关系表
- [ ] 1.2 记录所有仓库 URL、分支、本地目录的对应关系
- [ ] 1.3 记录部署流程和配置文件说明
- [ ] 1.4 更新 `CLAUDE.md`，增加环境隔离规范

## 2. 配置修复

- [ ] 2.1 创建 PROD 配置文件 `admin/_data/current_config.json`
- [ ] 2.2 创建 PROD 部署配置 `admin/_data/deploy/.deploy_config_prod.json`
- [ ] 2.3 验证 DEV 配置的 siteQR.url 指向 DEV 仓库
- [ ] 2.4 验证 PROD 配置的 siteQR.url 指向 PROD 仓库

## 3. 部署验证

- [ ] 3.1 检查 PROD 网站当前显示的产品分类
- [ ] 3.2 检查 DEV 网站当前显示的产品分类
- [ ] 3.3 对比两个环境的 config.js 差异
- [ ] 3.4 确认 PROD admin 的批量上传功能正常
- [ ] 3.5 确认 DEV admin 的批量上传功能正常

## 4. 代码修复

- [ ] 4.1 在部署脚本中添加仓库 URL 验证
- [ ] 4.2 清理 admin/ 目录，排除后端文件
- [ ] 4.3 确保 `generateSite` 函数不依赖后端 API
