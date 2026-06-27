## ADDED Requirements

### Requirement: 环境自动识别
管理后台 SHALL 通过 URL 自动识别当前环境。

#### Scenario: 识别灰度环境
- **WHEN** 用户访问 dev-tyla-rita-brand-site 的管理后台
- **THEN** 页面显示"🟢 灰度环境"标识

#### Scenario: 识别生产环境
- **WHEN** 用户访问 tyla-rita-brand-site 的管理后台
- **THEN** 页面显示"🔵 生产环境"标识

### Requirement: 环境切换链接
管理后台 SHALL 提供快捷链接跳转到另一个环境。

#### Scenario: 灰度后台显示切换链接
- **WHEN** 用户在灰度管理后台
- **THEN** 侧边栏显示"🔗 切换到生产环境"链接

#### Scenario: 生产后台显示切换链接
- **WHEN** 用户在生产管理后台
- **THEN** 侧边栏显示"🔗 切换到灰度环境"链接

#### Scenario: 点击切换链接
- **WHEN** 用户点击切换链接
- **THEN** 浏览器跳转到另一个环境的管理后台

### Requirement: 显示环境访问 URL
管理后台 SHALL 显示当前环境的网站访问 URL。

#### Scenario: 显示网站 URL
- **WHEN** 用户打开管理后台
- **THEN** 显示当前环境的网站访问 URL

#### Scenario: 显示管理后台 URL
- **WHEN** 用户打开管理后台
- **THEN** 显示当前环境的管理后台 URL
