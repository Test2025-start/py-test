## ADDED Requirements

### Requirement: CSS/JS 资源缓存破除

网站生成时 SHALL 为 HTML 中引用的 CSS 和 JS 文件 URL 添加版本号查询参数，确保每次部署后浏览器加载最新文件而非使用旧缓存。

#### Scenario: 首次生成网站

- **WHEN** 运行 `generate_site()` 生成网站
- **THEN** 生成的 `index.html` 中 CSS 引用形如 `css/style.css?v=20260713120000`
- **AND** JS 引用形如 `js/main.js?v=20260713120000` 和 `js/i18n.js?v=20260713120000`

#### Scenario: 重新生成后版本号更新

- **WHEN** 在不同时间再次运行 `generate_site()`
- **THEN** 版本号查询参数值不同，浏览器将其视为新文件并重新下载

#### Scenario: 部署后立即可见

- **WHEN** 部署修复后的 CSS 到 GitHub Pages
- **THEN** 用户打开网站时浏览器请求带新版本号的 CSS URL
- **AND** 获取到包含修复的最新 CSS 文件

### Requirement: 移动菜单 overlay 不透明

移动端菜单展开时的全屏 overlay SHALL 使用完全不透明的白色背景，防止底层深色内容透出影响可读性。

#### Scenario: 菜单展开时背景不透明

- **WHEN** 用户在页面顶部（hero 区域）点击汉堡菜单
- **THEN** `.nav-mobile` overlay 背景为 `#FFFFFF`（完全不透明）
- **AND** 底层 hero 区域的深色背景不透过 overlay

### Requirement: 移动菜单文字颜色硬编码

移动端菜单内的所有文字元素 SHALL 使用硬编码的深色颜色值，不依赖可被品牌配置覆盖的 CSS 变量。

#### Scenario: 品牌配置使用浅色 secondaryColor

- **WHEN** 品牌配置中 `secondaryColor` 设为浅色值（如 `#FFFFFF`）
- **AND** 用户打开移动端汉堡菜单
- **THEN** `.nav-mobile a` 链接文字仍为深色（`#1a1a2e`）
- **AND** 文字在白色 overlay 背景上清晰可读

### Requirement: 菜单展开时顶栏元素对比度

移动端菜单展开时，顶栏的 logo 文字、语言切换器文字、关闭按钮（X 图标）SHALL 强制使用深色，确保在白色 overlay 背景上可见。

#### Scenario: 页面顶部打开菜单

- **WHEN** 页面未滚动（nav 有 `.nav-white` 但无 `.scrolled` class）
- **AND** 用户点击汉堡菜单展开 `.nav-mobile`
- **THEN** logo 文字颜色为深色（`#1a1a2e`）
- **AND** 语言切换器文字颜色为深色（`#1a1a2e`）
- **AND** 关闭按钮（X）线条颜色为深色（`#1a1a2e`）

#### Scenario: 页面滚动后打开菜单

- **WHEN** 页面已滚动（nav 有 `.nav-white.scrolled`）
- **AND** 用户点击汉堡菜单展开 `.nav-mobile`
- **THEN** logo、语言切换器、关闭按钮保持深色（与未滚动时一致）

### Requirement: 语言下拉菜单可读性

移动端菜单展开时，语言切换器的下拉选项 SHALL 使用深色文字配白色背景，确保可读。

#### Scenario: 菜单展开后打开语言下拉

- **WHEN** 移动菜单已展开
- **AND** 用户点击语言切换器打开下拉菜单
- **THEN** 下拉菜单背景为白色（`#FFFFFF`）
- **AND** 语言选项文字为深色（`#1a1a2e`）
