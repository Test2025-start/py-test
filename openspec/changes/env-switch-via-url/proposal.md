## Why

灰度和生产是两个独立的环境，各有自己的管理后台。用户需要在两个环境之间切换。

**核心思路**：不需要复杂的切换机制，直接访问不同 URL 即可。

## What Changes

在管理后台添加**环境切换链接**，方便用户快速跳转到另一个环境的管理后台。

## Capabilities

### New Capabilities
- `env-switch-link`: 管理后台添加环境切换快捷链接

### Modified Capabilities

## Impact

- **管理后台** — 添加环境切换链接
- **用户体验** — 快速跳转到另一个环境
