## Context

DEV 网站（`https://test2025-start.github.io/dev-tyla-rita-brand-site/`）移动端汉堡菜单展开后，顶栏元素（logo、语言切换器、关闭按钮）白底白字不可见。上一轮修复（commit `66c09f2`）已在模板 CSS/JS 中添加 `nav-menu-open` class 逻辑，并已部署到 GitHub Pages。线上 CSS/JS 文件经抓取确认包含修复代码，但用户反馈"没有任何变化"。

**根因分析**：HTML 模板中 CSS/JS 引用使用静态 URL（`css/style.css`、`js/main.js`），无缓存破除参数。浏览器和 GitHub Pages CDN 会缓存这些文件。文件内容更新后 URL 不变，浏览器持续使用旧缓存，导致修复代码不可见。

**次要问题**：移动菜单样式依赖 `var(--color-dark)` CSS 变量，该变量可被品牌配置的 `secondaryColor` 覆盖。若未来配置为浅色，菜单文字将再次不可读。

**相关文件**：
- `qrcode_landing/template/index.html` - CSS/JS 引用（第 18、171、174 行）
- `qrcode_landing/template/css/style.css` - 移动菜单样式（第 189-212 行）
- `qrcode_landing/template/js/main.js` - 汉堡菜单交互（第 117-119 行）
- `qrcode_landing/configurator/core.py` - `generate_site()` 模板复制逻辑（第 342-369 行）

## Goals / Non-Goals

**Goals:**
- 确保部署后浏览器立即加载最新 CSS/JS，不受缓存影响
- 移动菜单展开时所有文字元素在白色 overlay 上清晰可读，且不受品牌颜色配置影响
- 保持 prod 网站不受影响（prod 使用独立仓库和分支）

**Non-Goals:**
- 不重构移动菜单的布局或动画
- 不修改 prod 网站的现有样式
- 不处理 admin 后台功能问题（批量上传等，另行处理）

## Decisions

### 1. 缓存破除：构建时注入版本号查询参数

**决策**：在 `generate_site()` 复制 `index.html` 后，将 `css/style.css` 替换为 `css/style.css?v={timestamp}`，`js/main.js` 替换为 `js/main.js?v={timestamp}`，`js/i18n.js` 替换为 `js/i18n.js?v={timestamp}`。

**理由**：查询参数变更后 URL 不同，浏览器视为新文件强制重新下载。每次生成站点时 timestamp 不同，确保每次部署生效。

**备选方案**：
- 文件名哈希（如 `style.a1b2c3.css`）：需要重命名文件并管理引用，复杂度高，GitHub Pages 无构建管线支持
- HTTP `Cache-Control` 头：GitHub Pages 不支持自定义响应头
- 手动版本号：容易遗忘，不如自动注入可靠

### 2. 移动菜单颜色硬编码

**决策**：`.nav-mobile` overlay 背景改为 `#FFFFFF`（不透明），`.nav-mobile a` 文字颜色改为 `#1a1a2e`（硬编码），`nav-menu-open` 状态下的顶栏元素也使用硬编码颜色。

**理由**：CSS 变量 `var(--color-dark)` 可被 `main.js` 中的 `B.secondaryColor` 覆盖。硬编码确保无论品牌配置如何，移动菜单始终可读。

**备选方案**：使用 `!important` 强制覆盖变量值：过于粗暴，影响其他使用 `--color-dark` 的元素。

### 3. `nav-mobile` overlay 完全不透明

**决策**：将 `background: rgba(255,255,255,0.98)` 改为 `background: #FFFFFF`。

**理由**：2% 透明度允许底层深色 hero 区域微透，在特定屏幕亮度和角度下可能影响可读性。完全不透明消除此隐患。

## Risks / Trade-offs

- **[风险] 版本号查询参数可能导致浏览器缓存膨胀** -> 每次部署产生新 URL，旧缓存自然过期。GitHub Pages 静态站点无缓存大小限制问题。
- **[风险] 硬编码颜色与品牌主题不一致** -> 仅限 `.nav-mobile` 内部元素，桌面端不受影响。移动菜单可读性优先于主题一致性。
- **[风险] `generate_site()` 中 HTML 后处理可能影响其他 `<link>`/`<script>` 标签** -> 使用精确字符串匹配替换，仅替换已知的三个文件引用。
