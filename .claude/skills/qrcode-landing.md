# QRCode 营销网站管理后台

## 描述
QRCode 营销落地页配置与部署系统。配置品牌/产品/联系方式，一键生成 Mejuri 风格静态营销站并部署到 GitHub Pages。

## 使用方式
输入 `/qrcode-landing` 或在对话中说"管理后台"、"部署网站"、"改产品"等即可调用。

---

## 关键地址

| 用途 | URL |
|------|-----|
| **管理后台 SPA** | `https://qrcode-admin-269202-8-1442353804.sh.run.tcloudbase.com/app` |
| **管理后台 Jinja2** | `https://qrcode-admin-269202-8-1442353804.sh.run.tcloudbase.com/login` |
| **短链接** | `https://test2025-start.github.io/dev-tyla-rita-brand-site/go` |
| **DEV 营销站** | `https://test2025-start.github.io/dev-tyla-rita-brand-site/` |
| **PROD 营销站** | `https://test2025-start.github.io/tyla-rita-brand-site/` |
| **静态后台** | `https://test2025-start.github.io/dev-tyla-rita-brand-site/admin/` |

默认登录：admin / admin123

---

## 核心操作

### 日常配置
- 改品牌信息、产品、联系方式 → 静态后台秒开
- 上传图片 → ImgBB 图床

### 生成部署（需 CloudRun）
- DEV 随意部署，PROD 需二次确认

### 环境隔离
- DEV：`dev-tyla-rita-brand-site` 仓库
- PROD：`tyla-rita-brand-site` 仓库

### 代码更新
- `tcb cloudrun deploy` 更新 CloudRun
