# QRCode 营销网站优化方案 · 实施路线图

> 版本：v1.0 | 日期：2026-06-10 | 分支：qrcode-landing-test

---

## 一、项目现状

```
py-test 仓库
├── main 分支 (线上运行)
└── qrcode-landing-test 分支 (本次所有优化实施分支)
```

### 系统构成
| 模块 | 文件 | 规模 |
|------|------|------|
| 核心业务 | `configurator/core.py` | 446 行 |
| GUI 桌面工具 | `configurator/gui.py` | 715 行 |
| Web 管理后台 | `admin/app.py` | 430 行 |
| 用户认证 | `admin/auth.py` | 136 行 |
| 营销站点模板 | `template/index.html` | ~1300 行 |
| 管理后台前端 | `template/admin/index.html` | ~1200 行 |

### 现状评分
- 功能完整性：9/10
- 代码质量：6/10
- 安全性：4/10
- 部署运维：6/10

---

## 二、核心架构：双重隔离

### 第一层：Git 分支隔离
```
main 分支 (🔒 保护线)
  └── 线上运行代码，本次优化零修改

qrcode-landing-test 分支 (🛠 开发战场)
  └── 所有环境隔离、安全加固、架构优化均在此完成
  └── 验证通过后 merge 回 main
```

### 第二层：环境部署隔离
```
DEV 环境 → py-test/gh-pages/site-dev/ → 开发者验证
PROD 环境 → 独立仓库 gh-pages/ → 用户访问
```

---

## 三、完整工作流

```
1. git checkout qrcode-landing-test
2. 修改代码/配置
3. 部署到 DEV → 自己验证效果
4. 验证通过 → git commit
5. git checkout main
6. git merge qrcode-landing-test
7. 管理后台切 PROD → 二次确认 → 发布
8. 正式上线
```

**安全出口：** 任何时候 `git checkout main` 就能回到改造前稳定版本。

---

## 四、优化清单（共13项）

### 安全加固 (1.5天)

| 编号 | 优化项 | 优先级 | 工时 | 内容 |
|------|--------|--------|------|------|
| 1 | 密码哈希升级 | P0 | 0.25天 | SHA-256 → pbkdf2_hmac |
| 2 | Token 加密存储 | P0 | 0.5天 | GitHub Token cryptography.fernet 加密 |
| 3 | SPA 认证接入后端 | P1 | 0.75天 | 前端登录调用 Flask API 验证 |

### 架构治理 (1.75天)

| 编号 | 优化项 | 优先级 | 工时 | 内容 |
|------|--------|--------|------|------|
| 4 | 废弃 GUI 桌面工具 | P1 | 0.25天 | 删除 gui.py(715行)，Web后台为唯一入口 |
| 5 | 提取共享部署模块 | P1 | 0.5天 | shared/deploy.py 消除重复代码 |
| 6 | 废弃 Jinja2 统一 SPA | P1 | 1天 | 删除 admin/templates/ 全部文件 |

### 代码质量 (2天)

| 编号 | 优化项 | 优先级 | 工时 | 内容 |
|------|--------|--------|------|------|
| 7 | JS/CSS 去内联化 | P2 | 1天 | 拆分为独立 .js/.css 文件 |
| 8 | 异常日志系统 | P1 | 0.5天 | logging 替代静默吞异常 |
| 9 | 产品图片索引修复 | P1 | 0.5天 | MD5 前8位替代序号硬编码 |

### 体验与运维 (2天)

| 编号 | 优化项 | 优先级 | 工时 | 内容 |
|------|--------|--------|------|------|
| 10 | 配置版本历史 | P2 | 0.5天 | 保留最近10个版本，支持回滚 |
| 11 | 在线预览 | P2 | 1天 | iframe 预览已生成站点 |
| 12 | Docker 部署支持 | P3 | 0.5天 | Dockerfile + docker-compose |

### 文档化 (0.5天)

| 编号 | 优化项 | 优先级 | 工时 | 内容 |
|------|--------|--------|------|------|
| 13 | Rule + Skill 文档化 | P0 | 0.5天 | 三文档驱动开发 |

---

## 五、实施路线图

### 阶段零：基础设施 (Day 0) ✅ 已完成
- [x] 从 main 创建 qrcode-landing-test 分支
- [x] 创建 docs/ 目录

### 阶段零点五：文档先行 (Day 0，进行中)
- [ ] 编写 plan.md（本文档）
- [ ] 编写 rule.md（开发规则）
- [ ] 编写 skill.md（标准化技能）
- [ ] 存入 qrcode_landing/docs/
- [ ] 同步到 .codebuddy/rules/ 和 .codebuddy/skills/

### 阶段一：环境隔离 (Day 1—1.5)
```
管理后台加环境切换器 → 配置文件拆分 → 部署逻辑适配 → DEV验证
```
验收标准：test分支改→DEV验证→merge main→PROD上线，全链路走通

### 阶段二：安全加固 (Day 2—2.5)
```
密码pbkdf2 → Token加密 → SPA认证 → DEV回归测试
```
验收标准：密码不可反查、Token加密落盘、SPA登录不可绕过

### 阶段三：代码质量+架构基础 (Day 3)
```
废弃GUI → 共享部署模块 → 错误日志 → 图片索引修复
```
验收标准：消除冗余代码、异常可追踪、图片索引稳定

### 阶段四：架构统一 (Day 4—5)
```
废弃Jinja2统一SPA → 完整回归测试 → merge main → PROD验证
```
验收标准：唯一管理后台、统一认证、前后端分离

### 阶段五：体验增强 (Week 2—3)
```
JS/CSS拆分 → 版本历史 → 在线预览 → Docker支持
```
验收标准：代码整洁、能回滚、能预览、能容器化部署

---

## 六、改动文件清单（仅 test 分支）

| 文件 | 操作 | 所属优化 |
|------|------|----------|
| `admin/app.py` | 重写 | 环境隔离 + 3,5,6,8 |
| `admin/auth.py` | 修改 | 1,3 |
| `admin/_data/` | 重构 | 环境隔离 |
| `configurator/core.py` | 修改 | 环境隔离 + 9 |
| `configurator/gui.py` | **删除** | 4 |
| `configurator/__main__.py` | 修改 | 4 |
| `shared/deploy.py` | 新建 | 5 |
| `template/index.html` | 重构 | 7 |
| `template/admin/index.html` | 重构 | 6,7,11 |
| `admin/templates/*.html` | 删除 | 6 |
| `template/css/` | 新建 | 7 |
| `template/js/` | 新建 | 7 |
| `admin/_data/config_history/` | 新建 | 10 |
| `Dockerfile` | 新建 | 12 |
| `docker-compose.yml` | 新建 | 12 |
| `docs/plan.md` | 新建 | 13 |
| `docs/rule.md` | 新建 | 13 |
| `docs/skill.md` | 新建 | 13 |
| `.codebuddy/rules/qrcode-landing.json` | 新建 | 13 |
| `.codebuddy/skills/qrcode-landing.json` | 新建 | 13 |

---

## 七、里程碑总览

| 里程碑 | 内容 | 预估时间 |
|--------|------|----------|
| M0 | test 分支创建、基础设施就绪 | Day 0 ✅ |
| M0.5 | 三文档就绪 (plan+rule+skill) | Day 0 |
| M1 | 环境隔离：DEV/PROD 分离 | Day 1.5 |
| M2 | 安全达标：密码/Token/SPA | Day 3 |
| M3 | 代码健康：消除冗余、异常追踪 | Day 3 |
| M4 | 架构整洁：统一 SPA、合并上线 | Day 5 |
| M5 | 体验完善：拆分/历史/预览/Docker | Week 3 |

---

## 八、安全回滚机制

| 场景 | 回滚方式 | 影响范围 |
|------|----------|----------|
| test分支改坏了 | `git checkout main`，删除 test 重建 | 无影响 |
| DEV部署有问题 | 重新修改→部署 DEV | 仅开发者可见 |
| merge后PROD有问题 | `git revert` merge commit | 短暂影响 PROD |
| 回到改造前 | `git checkout main` | 完全恢复 |

---

## 九、改造前后对比

| 维度 | 改造前 | 改造后 |
|------|--------|--------|
| 代码修改位置 | main 分支直接改 | qrcode-landing-test 分支 |
| 改坏影响 | 用户直接看到 | 仅 DEV 环境可见 |
| 回滚方式 | 手动 revert | 切回 main 即可 |
| 环境数量 | 1 (直接生产) | 2 (DEV + PROD) |
| 安全认证 | SHA-256 明文 | pbkdf2 加盐 |
| Token存储 | JSON明文 | 加密落盘 |
| 管理后台 | 两套并存 | 统一 SPA + API |
| GUI工具 | 715行冗余代码 | 已删除 |
| 部署代码 | 两份重复 | 共享模块 |
| 开发文档 | 无 | plan+rule+skill 三文档 |
| 部署方式 | 手动启动 | Docker 一行部署 |

---

## 十、核心理念

```
三文档驱动：plan 定方向 → rule 定规范 → skill 定操作
双重保护：   Git 分支隔离 + 环境部署隔离
安全出口：   main 分支永远保持稳定运行态

任何时候新人接手，看三份文档就能独立干活。
总计 7-10 工作日，从"胆战心惊改 main"升级为
"test 分支放心改 + DEV 环境放心测 + merge 再上线"
```
