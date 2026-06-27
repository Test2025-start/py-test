## ADDED Requirements

### Requirement: 图片上传在无后端环境下正常工作
管理后台的图片上传功能 SHALL 在纯静态部署环境（GitHub Pages）下正常工作，不依赖任何服务端 API。

#### Scenario: 有 ImgBB Key 时上传图片
- **WHEN** 用户已配置 ImgBB API Key 并选择图片文件上传
- **THEN** 系统将图片直传到 ImgBB CDN，返回 HTTPS URL，图片预览立即显示

#### Scenario: 无 ImgBB Key 时上传图片
- **WHEN** 用户未配置 ImgBB API Key 并选择图片文件上传
- **THEN** 系统将图片压缩后转为 base64 data URL，存储到配置字段中

#### Scenario: 上传失败时显示错误
- **WHEN** 图片上传过程中网络错误或 ImgBB 返回错误
- **THEN** 系统显示明确的错误提示（如"网络错误，请检查连接"或"ImgBB 上传失败: [具体原因]"）

#### Scenario: 不再调用 /api/upload 接口
- **WHEN** 用户在静态部署的管理后台上传图片
- **THEN** 系统 SHALL NOT 发起对 `/api/upload` 的 fetch 请求

### Requirement: 图片上传进度反馈
系统 SHALL 在图片上传过程中提供实时进度反馈。

#### Scenario: ImgBB 上传显示进度
- **WHEN** 图片正在上传到 ImgBB CDN
- **THEN** 界面显示"上传中... X%"进度条

#### Scenario: base64 转换显示处理状态
- **WHEN** 图片正在压缩并转为 base64
- **THEN** 界面显示"正在处理图片..."加载指示器
