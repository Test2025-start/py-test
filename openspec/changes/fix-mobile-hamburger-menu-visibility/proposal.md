## Why

移动端汉堡菜单展开后，顶栏元素（logo、语言切换器、关闭按钮）白底白字不可见。上一轮修复（`nav-menu-open` CSS class）已提交并部署到 GitHub Pages，但由于 CSS/JS 文件 URL 无缓存破除机制（cache-busting），浏览器和 CDN 持续返回旧版缓存文件，导致用户看不到任何变化。同时，移动菜单样式依赖 CSS 变量 `var(--color-dark)`，可被品牌配置覆盖为浅色，存在可读性隐患。

## What Changes

- 在 HTML 模板中为 CSS/JS 引用添加版本号查询参数（如 `css/style.css?v=20260713`），强制浏览器加载最新文件
- 网站生成时自动将版本号注入 HTML，确保每次部署后浏览器获取新文件
- 硬编码移动菜单 overlay 及其内部链接的颜色值，不再依赖 `var(--color-dark)`，防止品牌配置覆盖导致不可读
- 将 `.nav-mobile` 背景从 `rgba(255,255,255,0.98)` 改为 `#FFFFFF` 完全不透明，消除底层深色内容透出
- 为 `nav-menu-open` 状态下的 `lang-dropdown` 弹出层补充深色文字规则，确保语言选项也可读

## Capabilities

### New Capabilities
- `mobile-menu-readability`: 移动端汉堡菜单展开时的文字可读性保障——包括 overlay 背景不透明度、文字颜色硬编码、顶栏 chrome 元素对比度强制、以及 CSS/JS 资源缓存破除机制

### Modified Capabilities
<!-- 无现有 spec 需要修改 -->

## Impact

- `qrcode_landing/template/index.html` — CSS/JS 引用添加版本号查询参数
- `qrcode_landing/template/css/style.css` — 移动菜单颜色硬编码 + overlay 不透明 + 语言下拉可读性
- `qrcode_landing/configurator/core.py` — `generate_site()` 注入构建版本号到 HTML
- 部署流程：重新生成 `output_dev/` 后部署，浏览器自动获取带新版本号的 CSS/JS
