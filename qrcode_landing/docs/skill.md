# QRCode 营销网站 · 标准化操作技能

> 版本：v2.0 | 日期：2026-06-10 | 适用分支：qrcode-landing-test

---

## 零、自动运行模式 (AUTO-RUN)

### 核心原则
本项目所有开发、部署、Git 操作均在 `qrcode-landing-test` 分支上自动执行，**不需要任何人工确认**。

### 自动运行规则
1. **Git 操作自动执行**：commit、checkout、push 等操作全部自动运行，`requires_approval=false`
2. **文件写入自动执行**：所有代码文件、配置文件、文档自动写入，无需确认
3. **文件删除自动执行**：废弃代码、冗余文件的删除全部自动执行
4. **命令执行自动执行**：所有 shell 命令、Python 脚本自动运行
5. **main 分支保护**：绝对不修改 main 分支任何文件，只在 test 分支操作

### 实施流程自动化
```
Phase Start → 自动修改代码 → 自动 git add → 自动 git commit → 下一 Phase
```

### 不可逆操作保护
- main 分支零修改（硬约束）
- 所有改动在 test 分支完成
- 每阶段 commit 后自动验证 lint

---

## 技能索引

| 技能ID | 技能名称 | 用途 | 权限要求 |
|--------|----------|------|----------|
| deploy-dev | 部署到 DEV 环境 | 修改配置后部署到开发环境验证 | editor |
| deploy-prod | 发布到生产环境 | 验证通过后发布到正式站点 | admin |
| switch-env | 切换环境 | DEV/PROD 环境切换 | editor |
| rollback-config | 配置回滚 | 回滚到历史版本 | admin |
| add-product | 新增产品 | 添加新产品到配置 | editor |
| verify-dev | DEV 环境验证 | 部署前/后检查清单 | editor |
| view-history | 查看版本历史 | 浏览配置变更历史 | editor |
| export-config | 导出配置 | 导出当前配置为 JSON | editor |

---

## 技能详细定义

### 1. deploy-dev — 部署到 DEV 环境

**触发条件：** 用户在管理后台修改配置后，需要预览效果

**执行步骤：**
1. 确认当前环境为 DEV
2. 自动加载 `current_config_dev.json`
3. 调用 `generate_site()` 输出到 DEV 子目录 (`site-dev/`)
4. 执行 `deploy_to_github()` 推送到 `py-test` 仓库 `gh-pages/site-dev/`
5. 返回访问 URL：`https://Test2025-start.github.io/py-test/site-dev/`
6. 提示用户在浏览器打开验证

**关键配置：**
```python
# admin/app.py
DEV_CONFIG = {
    "repo_url": "https://github.com/Test2025-start/py-test.git",
    "branch": "gh-pages",
    "subdir": "site-dev",
    "config_file": "current_config_dev.json"
}
```

**输出目录结构：**
```
output/
└── site-dev/               ← DEV 专属子目录
    ├── index.html
    ├── config.js
    ├── admin/
    └── assets/
```

**验证方法：**
- 浏览器访问 `https://Test2025-start.github.io/py-test/site-dev/`
- 检查所有产品图片是否加载
- 检查中英文切换是否正常
- 检查微信/WhatsApp 入口是否正常

---

### 2. deploy-prod — 发布到生产环境

**触发条件：** DEV 验证通过，需要正式上线

**执行步骤：**
1. 环境切换到 PROD
2. 加载 `current_config.json`
3. 弹出二次确认对话框：
   - 显示即将发布的变更摘要
   - 要求输入发布理由（存入审计日志）
   - 要求确认 "我确认发布到生产环境"
4. 生成网站到 `output/prod/`
5. 推送 `output/prod/` 内容到独立仓库 gh-pages 根目录
6. 记录发布日志：时间、操作人、版本号、变更理由
7. 返回正式 URL

**关键配置：**
```python
# admin/app.py
PROD_CONFIG = {
    "repo_url": "https://github.com/Test2025-start/tyla-rita-brand-site.git",
    "branch": "gh-pages",
    "subdir": "",  # 根目录
    "config_file": "current_config.json"
}
```

**二次确认 UI：**
```
┌─ 🔴 发布到生产环境 ──────────────────────────┐
│                                                 │
│  ⚠️  此操作将立即影响所有用户                   │
│                                                 │
│  变更摘要：                                      │
│    · 品牌名称：Your Brand → Tyla Rita          │
│    · 新增产品：3 个                              │
│    · 联系方式：更新 WhatsApp 号码                │
│                                                 │
│  发布理由：_______________________              │
│                                                 │
│  ☐ 我确认发布到生产环境                          │
│                                                 │
│  [取消]              [🔴 确认发布]              │
└─────────────────────────────────────────────────┘
```

---

### 3. switch-env — 切换环境

**触发条件：** 开发者需要切换 DEV/PROD 工作环境

**执行步骤：**
1. 管理后台顶部点击环境切换器
2. 选择 DEV 或 PROD
3. 系统自动加载对应配置文件
4. 部署目标自动切换
5. 当前环境标识在界面顶部显示

**UI 位置：** 管理后台导航栏右侧
```
┌──────────────────────────────────────────────┐
│  QRCode 管理后台    [用户管理]  [DEV ▼] [退出] │
│                              ────────          │
│                              │ DEV   │ ← 绿色  │
│                              │ PROD  │ ← 红色  │
│                              ────────          │
└──────────────────────────────────────────────┘
```

---

### 4. rollback-config — 配置回滚

**触发条件：** 配置修改后发现问题，需要回到之前的版本

**执行步骤：**
1. 进入「版本历史」页面
2. 查看最近 10 个版本列表
3. 选择目标版本，点击「预览」
4. 确认后点击「回滚到此版本」
5. 系统将目标版本复制为当前配置
6. 新版本号自增（回滚本身也是一次变更）
7. 自动部署到 DEV 验证

**版本列表展示：**
```
版本历史：
------------------------------------------
v42  2026-06-10 14:30  admin  "新增3个产品"
v41  2026-06-10 12:15  admin  "更新品牌标语"
v40  2026-06-09 18:00  admin  "修改联系方式"
v39  2026-06-09 10:00  editor "产品图片更新"
...  (保留最近10个版本)
```

---

### 5. add-product — 新增产品

**触发条件：** 需要添加新产品到营销网站

**执行步骤：**
1. 管理后台 → 产品管理 → 「+ 添加产品」
2. 填写产品信息：
   - 中英文名称
   - 分类选择
   - 价格
   - 产品图片（支持本地上传或 URL）
   - 中英文描述
3. 保存 → 自动编号
4. 部署到 DEV 预览效果
5. 确认无误后发布到 PROD

**配置结构：**
```json
{
  "name": {"en": "Silver Earrings", "zh": "银耳环"},
  "category": {"en": "New Arrivals", "zh": "新品上市"},
  "price": "$35.00",
  "image": "https://example.com/earrings.jpg",
  "description": {
    "en": "Handcrafted sterling silver earrings.",
    "zh": "手工纯银耳环，优雅精致。"
  }
}
```

---

### 6. verify-dev — DEV 环境验证检查清单

**触发条件：** 每次 DEV 部署后自动提示

**检查项目：**
```
DEV 环境验证清单：
□ 页面正常加载（无白屏/报错）
□ Hero 区域图片显示正常
□ 产品列表显示完整（数量、图片、价格）
□ 分类过滤功能正常
□ 中英文切换正常
□ 微信二维码弹窗正常
□ WhatsApp 链接跳转正常
□ 网站 URL 链接正常
□ 移动端布局正常（375px 宽度测试）
□ 管理后台前端正常加载
□ 配置回显正确
□ 无浏览器控制台报错
```

**执行方式：**
- 自动弹窗提示验证清单
- 开发者逐项检查并勾选
- 全部通过后才允许 PROD 部署

---

### 7. view-history — 查看版本历史

**触发条件：** 用户需要了解配置变更记录

**执行步骤：**
1. 管理后台 → 版本历史
2. 列表展示最近 10 个版本
3. 点击版本查看完整配置对比
4. 高亮显示变更字段

**数据来源：** `_data/config_history/config_v{N}.json`

---

### 8. export-config — 导出配置

**触发条件：** 需要备份配置或迁移到其他环境

**执行步骤：**
1. 管理后台 → 设置 → 导出配置
2. 选择导出格式：JSON
3. 选择语言：仅中文/仅英文/双语
4. 下载 JSON 文件

---

## 技能调用方式

### 通过管理后台 UI
所有技能均可通过管理后台 Web 界面操作，无需命令行。

### 通过命令行（可选）
```bash
# 仅生成到本地
python -m configurator --config current_config_dev.json --output ./output/site-dev

# 生成并部署到 DEV
python -m shared.deploy --config current_config_dev.json --target dev

# 生成并部署到 PROD（需要二次确认）
python -m shared.deploy --config current_config.json --target prod --confirm
```

### 通过 API（供 SPA 调用）
```
POST /api/deploy-dev       → 部署到 DEV 环境
POST /api/deploy-prod      → 发布到 PROD 环境
POST /api/switch-env       → 切换环境
GET  /api/config/history   → 获取版本历史
POST /api/config/rollback  → 回滚配置
GET  /api/config/export    → 导出配置
```

---

## 技能状态码

| 技能 | 成功 | 失败场景 |
|------|------|----------|
| deploy-dev | 部署成功，返回 URL | 生成失败/推送失败 |
| deploy-prod | 发布成功，返回 URL | 未二次确认/推送失败 |
| rollback | 回滚成功，新版本号 | 目标版本不存在 |
| add-product | 产品已添加 | 必填字段缺失 |
| verify-dev | 检查完成 | 有未通过项目 |

---

## 依赖关系

```
add-product → deploy-dev → verify-dev → deploy-prod
     │                                          │
     └──── 所有修改必经 DEV 验证 ────────────────┘
```
