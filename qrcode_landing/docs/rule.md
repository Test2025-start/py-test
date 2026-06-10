# QRCode 营销网站 · 项目开发规则

> 版本：v1.0 | 日期：2026-06-10 | 适用分支：qrcode-landing-test

---

## 一、Git 工作流规范

### 1.1 分支策略
```
main                     ← 保护分支，不接受直接提交
qrcode-landing-test      ← 开发分支，所有改动在此完成
```

### 1.2 每日工作流
```bash
# 开始工作
git checkout qrcode-landing-test

# 完成一个子任务后
git add <files>
git commit -m "feat: 环境隔离 - 添加 DEV/PROD 切换器"

# 验证通过后合并
git checkout main
git merge qrcode-landing-test
```

### 1.3 Commit Message 格式
```
<type>: <简短描述>

类型：
  feat     - 新功能
  fix      - 修复 bug
  refactor - 重构（不改变功能）
  docs     - 文档变更
  chore    - 杂项（依赖、配置等）
  security - 安全相关修改

示例：
  feat: 环境隔离 - DEV/PROD 环境切换器
  security: 密码哈希升级为 pbkdf2_hmac
  refactor: 废弃 gui.py，Web 后台为唯一入口
  fix: 产品图片索引改用 MD5 前8位
```

### 1.4 禁止操作
- ❌ 在 main 分支上直接 git commit
- ❌ 使用 `git push --force` 到 main
- ❌ 跳过 `git merge` 直接在 main 上改代码

---

## 二、代码规范

### 2.1 Python 代码规范

**命名约定：**
- 函数/变量：`snake_case` — `deploy_to_github()`、`output_dir`
- 类名：`PascalCase` — `ConfiguratorApp`、`DeployManager`
- 常量：`UPPER_SNAKE_CASE` — `DATA_DIR`、`CONFIG_FILE`
- 私有函数：`_prefix` — `_load_config()`、`_parse_i18n()`

**类型注解：**
所有公共函数必须有类型注解：
```python
def deploy_to_github(
    output_dir: str,
    repo_url: str,
    branch: str,
    token: str,
) -> tuple[bool, str]:
    ...
```

**导入顺序：**
```python
# 1. 标准库
import json
import os
from pathlib import Path

# 2. 第三方库
from flask import Flask

# 3. 本地模块
from admin.auth import authenticate
```

**错误处理：**
```python
# ✅ 正确：使用 logging + 具体异常
import logging
logger = logging.getLogger(__name__)

try:
    result = risky_operation()
except FileNotFoundError as e:
    logger.error("配置文件不存在: %s", config_path, exc_info=True)
    raise
except Exception as e:
    logger.exception("未知错误")
    raise

# ❌ 错误：静默吞掉异常
try:
    result = risky_operation()
except:
    pass
```

### 2.2 前端代码规范

**HTML：**
- 使用语义化标签：`<nav>`, `<section>`, `<footer>`, `<article>`
- 属性使用双引号：`class="product-card"`
- 缩进：2 空格

**CSS：**
- 命名：BEM 风格 — `.product-card__image`、`.product-card--featured`
- 颜色：使用 CSS Variables — `var(--primary-color)`
- 响应式：移动优先（min-width 断点）

**JavaScript：**
- 使用 `const` 和 `let`，禁用 `var`
- 函数命名：`camelCase` — `loadProducts()`、`filterByCategory()`
- ES6+ 语法：箭头函数、模板字符串、解构

### 2.3 注释要求
- 模块级 docstring：描述模块用途
- 函数 docstring：描述参数、返回值、异常
- 复杂逻辑：行内注释解释「为什么」，而非「做什么」

---

## 三、环境切换规范

### 3.1 环境定义

| 环境 | 配置文件 | 部署目标 | 访问URL | 可见性 |
|------|----------|----------|---------|--------|
| DEV | `current_config_dev.json` | py-test/gh-pages/site-dev/ | Test2025-start.github.io/py-test/site-dev/ | 开发者 |
| PROD | `current_config.json` | 独立仓库 gh-pages/ | 正式域名 | 所有用户 |

### 3.2 切换流程
```
1. 管理后台顶部环境选择器切换 DEV/PROD
2. 切换后自动加载对应配置文件
3. 部署目标自动切换
4. PROD 发布时弹出二次确认
```

### 3.3 安全规则
- DEV 环境 Token 和 PROD 环境 Token 分开存储
- PROD 部署必须二次确认（输入理由 + 确认）
- PROD 配置修改自动记录审计日志

---

## 四、安全规范

### 4.1 密码策略
- 存储：使用 `hashlib.pbkdf2_hmac` + 随机 salt
- 默认密码（admin/admin123）首次登录强制修改
- 密码最小长度：8 位

```python
import hashlib
import os

def hash_password(password: str) -> str:
    salt = os.urandom(32)
    key = hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 100000
    )
    return salt.hex() + ':' + key.hex()

def verify_password(password: str, stored: str) -> bool:
    salt_hex, key_hex = stored.split(':')
    salt = bytes.fromhex(salt_hex)
    key = bytes.fromhex(key_hex)
    new_key = hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 100000
    )
    return new_key == key
```

### 4.2 Token 管理
- GitHub Token 使用 `cryptography.fernet` 加密存储
- Token 不写入日志
- Token 在内存中最小化暴露

```python
from cryptography.fernet import Fernet

# 初始化（首次运行时生成密钥）
def _get_cipher() -> Fernet:
    key_file = DATA_DIR / ".encryption_key"
    if not key_file.exists():
        key = Fernet.generate_key()
        key_file.write_bytes(key)
    return Fernet(key_file.read_bytes())

def encrypt_token(token: str) -> str:
    return _get_cipher().encrypt(token.encode()).decode()

def decrypt_token(encrypted: str) -> str:
    return _get_cipher().decrypt(encrypted.encode()).decode()
```

### 4.3 SPA 认证
- 前端登录请求发送到 Flask `/api/login` 端点
- 使用 session cookie 维持认证状态
- API 端点全部需要 `@login_required` 装饰器
- 敏感操作（删除产品、PROD部署）需要 `@admin_required`

### 4.4 敏感信息处理
- Secret Key 从环境变量读取，不硬编码
- 配置文件不提交到 Git（加入 .gitignore）
- 审计日志记录关键操作（谁、何时、做了什么）

---

## 五、文件组织规范

### 5.1 项目结构
```
qrcode_landing/
├── admin/                    # Web 管理后台
│   ├── app.py               # Flask 应用（纯 API + 环境隔离）
│   ├── auth.py              # 用户认证
│   ├── _data/               # 数据存储
│   │   ├── current_config.json       # PROD 配置
│   │   ├── current_config_dev.json   # DEV 配置
│   │   ├── users.json                # 用户数据
│   │   └── config_history/           # 配置版本历史
│   ├── static/              # 静态资源
│   └── templates/           # [待删除] Jinja2 模板
│
├── configurator/            # 网站生成器
│   ├── core.py              # 核心业务逻辑
│   ├── gui.py               # [待删除] 桌面 GUI
│   └── __main__.py          # CLI 入口
│
├── shared/                  # 共享模块
│   └── deploy.py            # Git 部署逻辑
│
├── template/                # 前端模板
│   ├── index.html           # 营销站点首页
│   ├── admin/
│   │   └── index.html       # 管理后台 SPA
│   ├── css/                 # [新建] 样式文件
│   └── js/                  # [新建] 脚本文件
│
├── docs/                    # 项目文档
│   ├── plan.md              # 优化方案
│   ├── rule.md              # 开发规则（本文档）
│   └── skill.md             # 标准化技能
│
└── output/                  # 生成产物（gitignore）
```

### 5.2 文件命名
- Python 文件：`snake_case.py`
- HTML 文件：`kebab-case.html`
- CSS/JS 文件：`kebab-case.css`、`kebab-case.js`
- 配置文件：`snake_case.json`

---

## 六、测试与验证规范

### 6.1 开发验证流程
```
1. 本地测试（手动运行 admin 和 configurator）
2. DEV 部署测试（部署到 site-dev/ 查看效果）
3. 回归测试（确保 main 已有功能不受影响）
4. 代码审查（自查改动是否符合规则）
```

### 6.2 验证检查清单
- [ ] 管理后台 DEV/PROD 切换正常
- [ ] DEV 部署到 site-dev/ 可访问
- [ ] PROD 部署二次确认弹窗生效
- [ ] 密码升级后旧密码失效（用户需重置）
- [ ] Token 加密后文件内容不可读
- [ ] gui.py 删除后 configurator 模块正常运行
- [ ] SPA 登录调用后端 API 认证
- [ ] 所有异常有日志输出
- [ ] 产品图片按 MD5 前8位命名

---

## 七、配置管理规范

### 7.1 配置文件结构
```json
// current_config.json (PROD)
{
  "version": 42,
  "updated_at": "2026-06-10T14:30:00Z",
  "updated_by": "admin",
  "brand": { ... },
  "products": [ ... ],
  ...
}
```

### 7.2 配置版本历史
- 每次保存自动生成版本号（自增）
- 保留最近 10 个版本
- 存储路径：`_data/config_history/config_v{version}.json`
- 支持查看历史版本和回滚到指定版本

---

## 八、禁止事项

- ❌ 在 main 分支上做任何代码修改
- ❌ 提交包含 Token/密码/密钥的代码
- ❌ 使用 `except:` 不带具体异常类型
- ❌ 在代码中硬编码路径（使用 Path 相对路径）
- ❌ 直接修改 `_data/` 下的 json 文件（通过管理后台操作）
- ❌ 跳过环境隔离直接部署到 PROD

---

## 九、参考文档

- 优化方案：`docs/plan.md`
- 标准化技能：`docs/skill.md`
- 原始方案：`PLAN.md`（项目根目录）
- 原始规则：`CLAUDE.md`（项目根目录）
