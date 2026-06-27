## ADDED Requirements

### Requirement: 上传图片自动压缩
系统 SHALL 在图片上传前自动压缩，控制输出文件体积。

#### Scenario: 大尺寸图片自动缩放
- **WHEN** 用户上传宽度或高度超过 1200px 的图片
- **THEN** 系统将图片等比缩放到 1200px 以内，保持宽高比

#### Scenario: JPEG 图片质量压缩
- **WHEN** 用户上传 JPEG 格式图片且无 ImgBB Key
- **THEN** 系统以 0.7 质量重新编码 JPEG，目标大小 < 200KB

#### Scenario: PNG 图片格式处理
- **WHEN** 用户上传 PNG 格式图片且无透明通道需求
- **THEN** 系统将 PNG 转为 JPEG 格式以减小体积

#### Scenario: 有 ImgBB Key 时保留原图
- **WHEN** 用户已配置 ImgBB API Key
- **THEN** 系统 SHALL NOT 压缩图片，直接上传原图到 ImgBB（支持最大 32MB）

### Requirement: 图片体积警告
系统 SHALL 在图片体积过大时提醒用户。

#### Scenario: base64 模式下图片超限时警告
- **WHEN** 压缩后的图片仍超过 200KB 且无 ImgBB Key
- **THEN** 系统显示警告"图片较大(XXXKB)，建议配置 ImgBB Key 上传高清图片"

#### Scenario: config.js 体积超限时警告
- **WHEN** 配置中所有 base64 图片总大小导致 config.js 超过 500KB
- **THEN** 系统在发布前显示"config.js 体积过大(XXXKB)，建议使用 ImgBB 图床"警告
