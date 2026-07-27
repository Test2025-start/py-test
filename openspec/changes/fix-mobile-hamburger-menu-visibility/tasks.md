## 1. CSS 移动菜单样式加固

- [x] 1.1 将 `.nav-mobile` 背景从 `rgba(255,255,255,0.98)` 改为 `#FFFFFF`（完全不透明）
- [x] 1.2 将 `.nav-mobile a` 文字颜色从 `var(--color-dark)` 改为硬编码 `#1a1a2e`
- [x] 1.3 将 `.nav-white.nav-menu-open .nav-logo` 和 `.lang-current` 颜色从 `var(--color-dark)` 改为硬编码 `#1a1a2e`
- [x] 1.4 将 `.nav-white.nav-menu-open .nav-toggle span` 背景从 `var(--color-dark)` 改为硬编码 `#1a1a2e`
- [x] 1.5 为 `.nav-white.nav-menu-open .lang-dropdown` 和 `.lang-option` 添加深色文字 + 白色背景规则，确保语言下拉可读

## 2. 构建时缓存破除

- [x] 2.1 在 `configurator/core.py` 的 `generate_site()` 中，复制 `index.html` 后注入版本号：将 `css/style.css` 替换为 `css/style.css?v={timestamp}`，`js/main.js` 替换为 `js/main.js?v={timestamp}`，`js/i18n.js` 替换为 `js/i18n.js?v={timestamp}`
- [x] 2.2 验证生成的 `index.html` 中三个资源引用均带版本号查询参数

## 3. 重新生成并部署 DEV

- [x] 3.1 运行 `py tools/generate_dev_site.py` 重新生成 `output_dev/`
- [x] 3.2 运行 `py -m shared.deploy --env dev` 部署到 GitHub Pages
- [x] 3.3 抓取线上 `index.html` 验证 CSS/JS 引用包含版本号查询参数
- [x] 3.4 抓取线上 CSS 验证移动菜单颜色已硬编码
- [x] 3.5 在浏览器无痕模式打开 DEV 网站，点击汉堡菜单，确认所有文字清晰可读
