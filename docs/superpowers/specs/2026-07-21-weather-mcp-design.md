# Weather MCP 设计文档

## 概述

一个用 Python 编写的 MCP（Model Context Protocol）Server，提供天气查询工具。AI 客户端（如 Claude Desktop）可通过 MCP 协议调用此工具，为用户查询指定城市的实时天气。

## 目标

- **学习目的**：掌握 MCP Server 的核心结构（Server 创建、Tool 注册、参数 Schema、返回格式、错误处理）
- **功能目的**：提供 `get_weather(city)` 工具，返回指定城市的天气信息

## 技术选型

| 组件 | 选择 | 理由 |
|------|------|------|
| MCP SDK | 官方 `mcp` 包的 `FastMCP` | 最简洁的 Python MCP 写法，装饰器风格 |
| 天气 API | `wttr.in` | 免费、免认证、支持中英文城市名、返回简洁文本 |
| HTTP 库 | `httpx` | 异步、现代、API 简洁 |
| 传输方式 | stdio | 最简单，Claude Desktop 原生支持 |
| Python 版本 | 3.10+ | MCP SDK 最低要求 |

## 架构

```
Claude/AI 客户端  <--(MCP协议/stdio)-->  Weather MCP Server  --(HTTP GET)-->  wttr.in API
```

### 文件结构

```
weather_mcp/
├── server.py        # MCP Server + Tool 定义（单文件）
├── requirements.txt # 依赖清单
└── README.md        # 运行与配置说明
```

## 组件设计

### 1. MCP Server

使用 `FastMCP` 创建 Server 实例：

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")
```

### 2. Tool: get_weather

**职责**：接收城市名，调用 wttr.in API，返回天气文本。

**参数 Schema**：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| city | str | 是 | 城市名，支持中英文（如 "北京"、"shanghai"、"New York"） |

**返回值**：字符串（FastMCP 自动包装为 MCP TextContent）

**实现逻辑**：

1. 校验 city 非空
2. 构造 URL：`https://wttr.in/{city}?format=3&lang=zh`
   - `format=3`：返回单行简洁格式，如 "北京: ☀️ +25°C"
   - `lang=zh`：天气描述使用中文
3. 用 httpx 发起 GET 请求（超时 10 秒）
4. 若 HTTP 状态码为 200，返回响应文本
5. 若状态码为 404，返回 "未找到城市：{city}，请检查城市名"
6. 若网络异常，返回 "查询天气失败，请稍后重试"

## 数据流

```
1. 用户问 AI："北京今天天气怎样？"
2. AI 识别意图，决定调用 get_weather 工具
3. AI 通过 MCP 协议发送请求：{"city": "北京"}
4. MCP Server 收到调用：
   a. 构造 URL：https://wttr.in/北京?format=3&lang=zh
   b. httpx GET 请求
   c. 解析返回文本
5. Server 返回："北京: ☀️ +25°C"
6. AI 根据结果组织自然语言回答用户
```

## 错误处理

| 场景 | 处理方式 | 返回内容 |
|------|---------|---------|
| city 为空字符串 | 直接返回提示 | "请提供城市名" |
| API 返回 404（城市不存在） | 捕获并提示 | "未找到城市：{city}，请检查城市名" |
| 网络超时/连接失败 | 捕获 httpx 异常 | "查询天气失败，请稍后重试" |
| API 返回其他错误状态码 | 检查状态码 | "查询失败，错误码：{status_code}" |

## 测试方式

### 1. MCP Inspector（开发调试）

```bash
mcp dev server.py
```

打开浏览器界面，手动调用 `get_weather`，验证不同城市名的返回结果。

### 2. Claude Desktop（集成测试）

在 Claude Desktop 配置文件中添加：

```json
{
  "mcpServers": {
    "weather": {
      "command": "python",
      "args": ["/absolute/path/to/weather_mcp/server.py"]
    }
  }
}
```

重启 Claude Desktop，询问天气问题验证工具被正确调用。

## 依赖

```
mcp[cli]>=1.0.0
httpx>=0.27.0
```

## 运行前提

- Python 3.10 或更高版本
- 已安装依赖：`pip install -r requirements.txt`
- 可访问外网（wttr.in API）

## 学习要点

完成此项目后将掌握：

1. MCP Server 的创建与启动方式
2. 用 `@mcp.tool()` 装饰器注册工具
3. 工具参数的 Schema 声明（类型注解即 Schema）
4. MCP 的返回格式（TextContent）
5. stdio 传输方式的工作原理
6. 如何用 MCP Inspector 调试
7. 如何在 Claude Desktop 中配置 MCP Server
