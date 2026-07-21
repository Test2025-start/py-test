# Weather MCP Server

一个基于 Python 的 MCP Server，提供天气查询工具。

## 功能

- `get_weather(city)` - 查询指定城市的实时天气

## 安装

```bash
pip install -r requirements.txt
```

## 运行

### 方式一：MCP Inspector（调试）

```bash
mcp dev server.py
```

### 方式二：Claude Desktop

在 Claude Desktop 配置文件中添加：

```json
{
  "mcpServers": {
    "weather": {
      "command": "python",
      "args": ["D:/599663/tylaChoi/py-test/weather_mcp/server.py"]
    }
  }
}
```

重启 Claude Desktop 后，询问 "北京天气怎样" 即可触发工具调用。

## 测试

```bash
pip install -r requirements-dev.txt
python -m pytest test_server.py -v
```

## 技术栈

- Python 3.10+
- mcp[cli] (FastMCP)
- httpx
- wttr.in API
