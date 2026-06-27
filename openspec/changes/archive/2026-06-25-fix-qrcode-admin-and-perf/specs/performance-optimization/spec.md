## ADDED Requirements

### Requirement: 管理后台启动性能优化
管理后台 SHALL 在 3 秒内完成首屏渲染。

#### Scenario: 懒加载配置数据
- **WHEN** 用户打开管理后台页面
- **THEN** 系统先显示登录界面，不预加载 config.js

#### Scenario: 登录后按需加载配置
- **WHEN** 用户成功登录
- **THEN** 系统才开始加载配置数据，显示加载指示器

#### Scenario: 缓存已加载的配置
- **WHEN** 用户在不同页面间切换
- **THEN** 系统使用已缓存的配置数据，不重复请求

### Requirement: 减少不必要的网络请求
系统 SHALL 最小化启动时的网络请求数量。

#### Scenario: 合并 session 和 config 请求
- **WHEN** 用户登录后初始化应用
- **THEN** 系统将 session 检查和 config 加载合并，减少请求数

#### Scenario: 移除冗余的 GitHub raw 请求
- **WHEN** 管理后台尝试加载 config.js
- **THEN** 系统 SHALL NOT 先尝试相对路径再 fallback 到 GitHub raw URL，直接使用相对路径

### Requirement: 非关键初始化延迟执行
系统 SHALL 延迟执行非关键的初始化逻辑。

#### Scenario: 部署日志延迟加载
- **WHEN** 仪表盘页面渲染完成
- **THEN** 部署日志在页面空闲时才加载（使用 requestIdleCallback 或 setTimeout）
