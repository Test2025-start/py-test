---
name: qrcode-landing
description: QRCode 营销网站生成与部署技能。当用户需要配置品牌信息、管理产品、生成 Mejuri 风格营销网站、部署到 GitHub Pages、或操作二维码落地页时，应使用此技能。支持 Web 管理后台、桌面 GUI、CLI 三种配置方式。
---

# QRCode 营销网站生成

## 🔴 强制铁律（开工必读！）

> **AI 在处理 qrcode-landing 任何任务前，必须先读这两个文档：**
>
> 1. **主蓝图**: `qrcode_landing/PROJECT_BLUEPRINT.md`
> 2. **本 SKILL.md** 全文
>
> **不读文档直接操作 = 违规！会导致生产事故！**

### 铁律1：PROD 部署必须人工确认

任何影响 PROD 线上的操作，必须等待用户明确回复"确认"才能执行：

| 必须确认的操作 | 风险等级 |
|---------------|---------|
| 修改 `output/test_site/` 下任何文件 | 🔴 高 |
| `git push` 到 `tyla-rita-brand-site` 仓库 | 🔴 致命 |
| `git push --force` 到 `gh-pages` 分支 | 🔴 致命 |
| 调用 `generateSite(true)` 发布到线上 | 🔴 致命 |
| 运行 `sync_dev_to_prod.py` 推送脚本 | 🔴 致命 |
| 覆盖 `config.live.js` | 🔴 致命 |

### 铁律2：环境判断自检

操作前必须自问并显示给用户：

```
□ 这是 DEV 还是 PROD？
□ 目标仓库地址是什么？
□ 读取的是哪个配置文件？
   - DEV → admin/_data/current_config_dev.json
   - PROD → admin/_data/current_config_prod.json
□ 这个操作会影响线上吗？
```

### 铁律3：三大仓库绝不混淆

| 仓库 | 分支 | 用途 | 危险等级 |
|------|------|------|---------|
| `Test2025-start/py-test` | `qrcode-landing-test` | 源码 | 🟡 低 |
| `Test2025-start/tyla-rita-brand-site` | `gh-pages` | **PROD 客户访问** | 🔴 致命 |
| `Test2025-start/dev-tyla-rita-brand-site` | `main` | DEV 测试 | 🟠 中 |

---

## 概述

本技能用于创建和维护基于 QRCode 的营销落地页网站。网站采用全球评分第一的 **Mejuri** 轻奢风格，通过 `config.live.js` 配置文件驱动，支持中英文双语切换。

## 四层架构

```
configurator/           ← 桌面配置工具 (GUI/CLI)
admin/                  ← Web 管理后台 (Flask API)
template/index.html     ← 前端网站模板 (SPA)
output/                 ← 生成产物 (静态部署)
```

## 配置方式

| 方式 | 入口 | 适用场景 |
|------|------|---------|
| Web 管理后台 | `admin/index.html` → Flask | 手机&电脑通用 |
| 桌面 GUI | `QRCodeConfigurator.exe` | 离线环境 |
| CLI | `python -m configurator --config ...` | 批量/脚本化 |

## 核心操作流程

### 部署到 DEV 环境
1. 确认 DEV 环境
2. 加载 `current_config_dev.json`
3. 执行 `generate_site(site-dev/)`
4. 部署到 `py-test/gh-pages/site-dev/`
5. 返回 DEV URL: `https://Test2025-start.github.io/py-test/site-dev/`

### 发布到生产环境
1. 确认 PROD 环境
2. 加载 `current_config.json`
3. 二次确认对话框（生产部署需要管理员确认）
4. 执行 `generate_site()`
5. 部署到独立仓库 `gh-pages/`
6. 记录审计日志

### 环境切换
- DEV/PROD 环境切换，加载对应配置文件

### 配置回滚
1. 查看版本历史
2. 选择目标版本
3. 预览确认
4. 恢复配置，版本号自增

### 新增产品
1. 填写产品信息（中英文名称、分类、价格、描述）
2. 上传产品图片（支持 ImgBB 图床）
3. 保存配置
4. 部署 DEV 验证效果

### DEV 环境验证清单
- 页面正常加载
- Hero 图片显示
- 产品列表完整
- 分类过滤正常
- 中英文切换
- 微信二维码
- WhatsApp 跳转
- 响应式布局
- 管理后台加载
- 无控制台报错

## i18n 多语言规则

所有面向用户的文本字段使用以下结构：
```json
{ "en": "English text", "zh": "中文文本" }
```

`config.live.js` 的 `i18n.defaultLanguage` 设置默认语言。

## 增量部署规则

部署前拉取远程 `config.live.js`，使用 `deepMerge(remoteConfig, localConfig)` 深度合并，本地修改优先覆盖，未修改字段保留远程版本。

## 关键文件

| 文件 | 用途 |
|------|------|
| `configurator/core.py` | 核心业务逻辑（配置校验、网站生成） |
| `configurator/gui.py` | Tkinter GUI 界面 |
| `configurator/__main__.py` | CLI/GUI 路由入口 |
| `admin/app.py` | Flask API 后端 |
| `admin/auth.py` | 用户认证 |
| `template/index.html` | 主站 SPA 模板 |
| `template/admin/index.html` | 管理后台 SPA |
| `PLAN.md` | 方案设计文档 |
| `CLAUDE.md` | 开发规则文档 |
| `SKILL.md` | 本文件 |

## 开发规则参考

项目详细规则见 `.codebuddy/rules/qrcode-landing-configurator.mdc`，包含：
- Mejuri 风格设计规范（颜色、字体、间距、区块布局）
- 响应式断点规则（xs/sm/md/lg/xl）
- 打包配置规则（PyInstaller spec）
- 文件命名规范
- 空状态处理与错误处理规则
