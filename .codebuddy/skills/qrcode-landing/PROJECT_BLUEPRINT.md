# QRCode 营销网站 — 完整项目蓝图

> **版本**: v2.0 | **更新日期**: 2026-06-27  
> **目的**: 消除 AI 幻觉、防止生产事故、统一团队认知

---

## 一、核心概念：这是三个独立的东西

```
┌─────────────────────────────────────────────────────────────┐
│                      你在电脑上的工作区                        │
│                                                             │
│  D:\599663\tylaChoi\py-test\                                │
│  └── qrcode_landing\          ← 【源码】(1个 Git 仓库)      │
│      ├── admin/                管理后台代码                     │
│      ├── template/            网站模板                         │
│      ├── shared/              部署工具                         │
│      ├── assets/              图片资源                         │
│      └── output/                                              │
│          ├── test_site/       ← 【PROD输出】(独立Git仓库)     │
│          │   ├── config.live.js    ← 线上运行的配置           │
│          │   ├── index.html        ← 主站页面               │
│          │   └── admin/index.html ← 后台页面               │
│          └── (output_dev/)     ← 【DEV输出】(独立Git仓库)     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼ 推送后
┌─────────────────────────────────────────────────────────────┐
│                    GitHub 上的 2 个仓库                       │
│                                                             │
│  📦 tyla-rita-brand-site.git  ──→ gh-pages 分支             │
│     ↓                                                        │
│  https://test2025-start.github.io/tyla-rita-brand-site/     │
│  ████████████████████████████████████████████ PROD 线上 ████ │
│                                                             │
│  📦 dev-tyla-rita-brand-site.git ──→ main 分支              │
│     ↓                                                        │
│  https://test2025-start.github.io/dev-tyla-rita-brand-site/  │
│  ████████████████████████████████████████████ DEV 测试 ████ │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、三大仓库对照表

| # | 仓库名称 | 本地路径 | 远程地址 | 分支 | 用途 |
|---|---------|---------|---------|------|------|
| **①** | **py-test** | `D:\...\py-test\` (根) | `Test2025-start/py-test` | `qrcode-landing-test` | 源码仓库 |
| **②** | **tyla-rita-brand-site** | `qrcode_landing/output/test_site/` | `Test2025-start/tyla-rita-brand-site` | `gh-pages` | **PROD 线上** |
| **③** | **dev-tyla-rita-brand-site** | `qrcode_landing/output_dev/` (或同级) | `Test2025-start/dev-tyla-rita-brand-site` | `main` | **DEV 测试** |

### ⚠️ 关键规则

> **绝对不能搞混的事情：**
>
> 1. **仓库 ① ≠ 仓库 ②③** — 它们是完全不同的 Git 仓库！
> 2. **推送到 ② = 部署到 PROD 网址** — 客户能看到！
> 3. **推送到 ③ = 部署到 DEV 网址** — 只有测试用！
> 4. **修改源码 → 推 ①**；**发布网站 → 推 ②或③**
> 5. **两个网站风格/内容可以完全不同** — 各有各的配置！

---

## 三、环境详细对照

| 项目 | DEV 环境 | PROD 环境 |
|------|----------|-----------|
| **线上网址** | https://test2025-start.github.io/**dev-tyla-rita-brand-site**/ | https://test2025-start.github.io/**tyla-rita-brand-site**/ |
| **管理后台** | .../dev.../admin/ | .../tyla.../admin/ |
| **GitHub 仓库** | `dev-tyla-rita-brand-site.git` | `tyla-rita-brand-site.git` |
| **分支** | `main` | `gh-pages` |
| **本地输出目录** | `output_dev/` | `output/test_site/` |
| **配置文件位置** | `admin/_data/current_config_dev.json` | ❌ **不存在！需要创建！** |
| **部署凭证文件** | `_data/deploy/.deploy_config_dev.json` | ❌ **不存在！需要创建！** |
| **默认账号** | admin / admin123 | admin / admin123 |

---

## 四、配置数据流（最关键的部分！）

```
用户操作                    存储位置                  发布目标
─────────                  ────────                  ────────

在管理后台修改品牌/产品 
        ↓
    保存到 localStorage (浏览器)
    同时保存到 JSON 文件?
        ↓
    [DEV] current_config_dev.json  → output_dev/config.live.js → 推送到 ③号仓库
    [PROD] ??? (缺失!)             → output/test_site/config.live.js → 推送到 ②号仓库
    
    ⚠️ 问题：PROD 没有对应的 JSON 文件！
    ⚠️ 导致 AI 经常把默认配置覆盖到 PROD
```

### 配置文件清单

| 文件 | 路径 | 作用 | 当前状态 |
|------|------|------|---------|
| `current_config_dev.json` | `admin/_data/` | DEV 的"真相"配置 | ✅ 存在 (9.4KB) |
| `current_config_prod.json` | `admin/_data/` | **PROD 的"真相"配置** | ❌ **缺失！需创建！** |
| `.deploy_config_dev.json` | `admin/_data/deploy/` | DEV 的 Token + 仓库信息 | ✅ 存在 |
| `.deploy_config_prod.json` | `admin/_data/deploy/` | **PROD 的 Token + 仓库信息** | ❌ **缺失！需创建！** |
| `config.live.js` | `output_dev/` | DEV 线上运行的配置 | ✅ 自动生成 |
| `config.live.js` | `output/test_site/` | **PROD 线上运行的配置** | ⚠️ 可能被误改 |

---

## 五、完整部署流程图

### 流程 A：从管理后台发布（正常流程）

```
┌──────────┐    保存配置     ┌──────────────┐    点"发布"    ┌──────────┐
│ 管理后台  │ ───────────→ │ localStorage │ ──────────→ │ 生成     │
│ (浏览器) │               │ + JSON文件?  │              │ config.  │
└──────────┘               └──────────────┘              │ live.js  │
                                                          └────┬─────┘
                                                               │
                               ┌──────────────────────────────┘
                               ↓
                    ┌─────────────────────┐
                    │   选择目标环境        │
                    ├─────────────────────┤
                    │ [DEV] → 推送到仓库③   │
                    │ [PROD] → 推送到仓库②  │
                    └─────────┬───────────┘
                              │
              ┌───────────────┼───────────────┐
              ↓               ↓               ↓
        ┌──────────┐   ┌──────────┐   ┌──────────┐
        │ main 分支│   │ gh-pages  │   │  等待确认 │
        │ 仓库③   │   │ 分支仓库② │   │  (危险!) │
        └────┬────┘   └────┬─────┘   └──────────┘
             │             │
             ▼             ▼
   https://test..../dev-..   https://test..../tyla..
   (DEV 测试)              (PROD 正式)
```

### 流程 B：AI 操作时的风险点（事故高发区）

```
⚠️ AI 常犯的错误：

❌ 错误1: "恢复 PROD 配置"
   → 用了 DEFAULT_CONFIG（默认值）
   → 结果：LUXE Jewelry 变成了 Your Brand
   → 影响：客户看到的网站内容全变了！

❌ 错误2: "把 DEV 同步到 PROD"
   → 直接把 DEV 的 config 复制到 PROD 目录
   → 结果：两个网站变成一样了
   → 影响：如果两个网站本应不同，就出事了！

❌ 错误3: 推错仓库
   → 把 PROD 配置推送到了 DEV 仓库（或反之）
   → 结果：测试环境变成了生产内容

❌ 错误4: 读取了错误的配置文件
   → 把 localStorage 缓存当成真实来源
   → 结果：基于过时数据做决策
```

---

## 六、目录结构全景图

```
qrcode_landing/                          ← 源码根 (仓库①)
│
├── admin/                                ← Flask 管理后台
│   ├── app.py                            主应用 API
│   ├── auth.py                           用户认证
│   ├── static/index.html                 SPA 前端 (Flask版)
│   ├── templates/                        Jinja2 服务端模板
│   │
│   └── _data/                            ★ 核心数据目录 ⭐
│       ├── users.json                    用户账号
│       ├── current_config_dev.json       DEV 配置 ⭐
│       ├── current_config_prod.json      PROD 配置 ⚠️ 缺失!
│       └── deploy/
│           ├── .deploy_config_dev.json   DEV 凭证 ⭐
│           └── .deploy_config_prod.json  PROD 凭证 ⚠️ 缺失!
│
├── template/                             ← 网站前端模板 (纯静态)
│   ├── index.html                        主站 SPA
│   ├── css/style.css                     样式表
│   ├── js/main.js + i18n.js              前端逻辑
│   └── admin/index.html                  后台 SPA (91KB, 含所有JS)
│
├── assets/                               ← 图片资源
│   └── dev_images/                       SVG 占位图 (12个)
│
├── shared/                               ← 共享工具模块
│   ├── deploy.py                         Git 部署逻辑
│   └── config_merge.py                   配置合并工具
│
├── configurator/                         ← 桌面 GUI 工具
│   ├── core.py / gui.py                  业务逻辑+界面
│   └── packager.py                       PyInstaller 打包
│
├── scripts/                              ← 运维脚本 (新增)
│   └── sync_dev_to_prod.py               DEV→PROD 同步脚本
│
├── generate_config.py                    配置生成器
├── push_all.bat                          一键双仓库推送
│
├── output/                               ← 输出目录
│   └── test_site/                        ← PROD 输出 (仓库②)
│       ├── .git/                         独立 Git 仓库!
│       ├── config.live.js                ⚠️ 线上运行配置
│       ├── index.html                    主站页面
│       ├── admin/                        后台页面
│       └── assets/                      图片资源
│
└── ARCHITECTURE.md                       架构文档 (4处同步)
    CLAUDE.md                             Claude Code 规则
    SKILL.md                              技能描述
    README.md                             用户手册
```

---

## 七、关键文件速查表

### 必须记住的核心事实

| 事实 | 详情 |
|------|------|
| **源码仓库** | `Test2025-start/py-test` → 分支 `qrcode-landing-test` |
| **PROD 仓库** | `Test2025-start/tyla-rita-brand-site` → 分支 `gh-pages` |
| **DEV 仓库** | `Test2025-start/dev-tyla-rita-brand-site` → 分支 `main` |
| **PROD 网址** | `test2025-start.github.io/tyla-rita-brand-site/` |
| **DEV 网址** | `test2025-start.github.io/dev-tyla-rita-brand-site/` |
| **DEV 配置文件** | `admin/_data/current_config_dev.json` ✅ |
| **PROD 配置文件** | ❌ **不存在（必须创建！）** |
| **DEV Token** | 在 `.deploy_config_dev.json` 里 |
| **PROD Token** | ❌ **不存在（必须在后台填过！）** |

### AI 操作前必须检查的清单

```
□ 我知道要操作哪个环境？(DEV 还是 PROD?)
□ 我知道目标仓库地址吗？
□ 我有正确的 Token 吗？
□ 我要读取哪个配置文件？
□ 这个操作会影响线上吗？
□ 如果影响线上，用户确认了吗？
□ 操作前我备份了吗？
```

---

## 八、事故预防规则（给 AI 和人类）

### 规则 1：环境隔离铁律

```
NEVER:
  - 把 DEV 配置直接覆盖到 PROD
  - 把默认配置 (DEFAULT_CONFIG) 当成 PROD 配置
  - 在不知道目标环境的情况下执行部署
  
ALWAYS:
  - 先确认: "这是给 DEV 还是 PROD?"
  - PROD 操作必须读取 PROD 配置文件
  - 推送前显示目标仓库和网址确认
  - 大改动先备份 config.live.js
```

### 规则 2：配置文件优先级

```
PROD 真实配置 > localStorage 缓存 > 默认值 > DEV 配置

即：
  - 要看 PROD 真正的内容 → 读 current_config_prod.json
  - 如果 prod.json 不存在 → 从线上 config.live.js 反向获取
  - 绝对不能用 DEFAULT_CONFIG 替换 PROD！
```

### 规则 3：双仓库推送安全协议

```
push_all.bat 的问题：
  - 使用 --force 推送 gh-pages (危险!)

正确做法：
  1. 使用 shared/deploy.py 的增量部署 (不用 force)
  2. 或者每次推送前 git pull 再 push
  3. 推送后立即验证线上内容
```

---

## 九、当前状态（env-safety-guardrails 实施后）

| 项目 | 严重程度 | 状态 |
|--------|---------|------|
| `current_config_prod.json` 文件 | 🔴 致命 | ✅ 已创建（从线上反向提取） |
| `app.py` 读错 PROD 文件名 bug | 🔴 致命 | ✅ 已修复（改读 `current_config_prod.json`，经注册表；测试验证返回 "LUXE Jewelry" 而非 "Your Brand"） |
| PROD 永不回退 DEFAULT_CONFIG | 🔴 致命 | ✅ 已代码强制（fail-loud，缺失/损坏即抛错中止） |
| 环境注册表 `env_registry.json` | 🟠 高 | ✅ 已建立（唯一权威 + schema 校验） |
| 部署单一入口 + 护栏（Flask/CLI） | 🟠 高 | ✅ 已实施（`shared.deploy.deploy()`：目标展示/diff/确认门/非强推/部署后校验） |
| `push_all.bat` 强推 PROD | 🟠 高 | ✅ 已移除 `--force`，改走护栏入口 |
| 静态 SPA 部署护栏 | 🟠 高 | ✅ 已实施（`envConfig` URL 锁定目标 + 部署前 diff + PROD 确认 + 部署后校验） |
| 文档单一真源 + drift 检测 | 🟠 高 | ✅ 已实施（`scripts/sync_docs.py` + `--check`） |
| 回滚机制 | 🟡 中 | 🟡 部分完成（Flask 侧 `config_history` 已有；静态 SPA 侧待补） |

---

## 十一、AI 工作强制铁律（最高优先级！）

> **🔴 致命规则：AI 每次开始工作前必须先读以下两个文档！**

### 铁律 1：开工前必读

```
AI 每次开始处理 qrcode_landing 相关任务前，必须执行：

1. 读取主文档：qrcode_landing/PROJECT_BLUEPRINT.md
2. 读取当前工具的 skill 文档：
   - CodeBuddy: .codebuddy/skills/qrcode-landing/SKILL.md
   - Claude:    .claude/skills/qrcode-landing/SKILL.md  
   - Cursor:    .cursor/skills/qrcode-landing/SKILL.md

不允许直接开始操作代码！
```

### 铁律 2：PROD 部署必须人工确认

```
任何会影响 PROD 线上网站的操作，必须满足：

✅ 操作类型清单（必须人工确认）：
  - 修改 output/test_site/ 下的任何文件
  - git push 到 tyla-rita-brand-site 仓库
  - git push --force 到 gh-pages 分支
  - 调用 generateSite(true) 发布到线上
  - 运行 sync_dev_to_prod.py 推送脚本
  - 任何覆盖 config.live.js 的操作

✅ 确认流程：
  1. 显示将要执行的操作
  2. 显示目标仓库和分支
  3. 显示变更 diff 摘要
  4. 等待用户明确回复 "确认" / "yes" / "OK"
  5. 用户不确认 → 终止操作

❌ 严禁行为：
  - 自动部署 PROD 不询问
  - 用 "用户之前同意过" 作为借口跳过确认
  - 静默执行 git push
```

### 铁律 3：环境判断检查表

```
AI 操作前自问：

□ 这是 DEV 还是 PROD？
□ 目标仓库地址是什么？(必须显示给用户)
□ 我读取的是哪个配置文件？
   - DEV → admin/_data/current_config_dev.json
   - PROD → admin/_data/current_config_prod.json
□ 这个操作会影响线上吗？
□ 如果影响 PROD 线上 → 必须停！人工确认！
```

---

## 十、快速命令参考

```bash
# 查看 PROD 本地状态
cd qrcode_landing/output/test_site
git status
git log --oneline -5

# 查看 DEV 本地状态
cd ../output_dev  (或 output_dev/)
git status
git log --oneline -5

# 查看源码仓库状态
cd ../../
git status
git log --oneline -5 -- qrcode-landing-test

# 对比两环境的配置差异
diff admin/_data/current_config_dev.json <prod-config>

# 打开两个网站对比
Start-Process "https://test2025-start.github.io/tyla-rita-brand-site/"
Start-Process "https://test2025-start.github.io/dev-tyla-rita-brand-site/"
```

---

*文档结束。如有疑问，请对照此蓝图核实后再操作。*
