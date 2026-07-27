# Weather MCP 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 用 Python 编写一个 MCP Server，提供 `get_weather(city)` 工具，调用 wttr.in API 返回天气信息。

**Architecture:** 单文件 MCP Server，使用 FastMCP 装饰器注册工具，通过 stdio 传输与 AI 客户端通信。核心天气查询逻辑与 MCP 注册在同一个 `server.py` 中，测试通过 mock httpx 实现隔离。

**Tech Stack:** Python 3.10+、mcp[cli]（FastMCP）、httpx、pytest

## Global Constraints

- Python 版本：3.10+
- 依赖：`mcp[cli]>=1.0.0`、`httpx>=0.27.0`、`pytest>=8.0.0`（开发依赖）
- 天气 API：`https://wttr.in/{city}?format=3&lang=zh`
- 传输方式：stdio
- 项目目录：`d:\599663\tylaChoi\py-test\weather_mcp\`

---

## 文件结构

| 文件 | 职责 |
|------|------|
| `weather_mcp/server.py` | MCP Server 定义、get_weather 工具实现、main 入口 |
| `weather_mcp/test_server.py` | get_weather 的单元测试（mock httpx） |
| `weather_mcp/requirements.txt` | 运行依赖 |
| `weather_mcp/README.md` | 运行与配置说明 |

---

### Task 1: 项目脚手架

**Files:**
- Create: `weather_mcp/requirements.txt`
- Create: `weather_mcp/server.py`（空骨架）
- Create: `weather_mcp/test_server.py`（空骨架）

**Interfaces:**
- Consumes: 无
- Produces: 项目目录结构、已安装的依赖环境

- [ ] **Step 1: 创建项目目录**

```bash
mkdir weather_mcp
```

- [ ] **Step 2: 创建 requirements.txt**

写入 `weather_mcp/requirements.txt`：

```
mcp[cli]>=1.0.0
httpx>=0.27.0
```

- [ ] **Step 3: 创建开发依赖文件**

写入 `weather_mcp/requirements-dev.txt`：

```
-r requirements.txt
pytest>=8.0.0
```

- [ ] **Step 4: 安装依赖**

Run:
```bash
cd weather_mcp && pip install -r requirements-dev.txt
```
Expected: 成功安装 mcp、httpx、pytest 及其依赖包

- [ ] **Step 5: 创建 server.py 空骨架**

写入 `weather_mcp/server.py`：

```python
"""Weather MCP Server - 提供天气查询工具"""

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")


def get_weather(city: str) -> str:
    """查询指定城市的实时天气。

    Args:
        city: 城市名，支持中英文（如 "北京"、"shanghai"、"New York"）

    Returns:
        天气信息文本
    """
    # 将在 Task 2 中实现
    pass


if __name__ == "__main__":
    mcp.run()
```

- [ ] **Step 6: 创建 test_server.py 空骨架**

写入 `weather_mcp/test_server.py`：

```python
"""get_weather 工具的单元测试"""

from server import get_weather
```

- [ ] **Step 7: 验证 import 不报错**

Run:
```bash
cd weather_mcp && python -c "from server import get_weather; print('OK')"
```
Expected: 输出 `OK`

- [ ] **Step 8: 提交**

```bash
git add weather_mcp/
git commit -m "feat: scaffold weather MCP project structure"
```

---

### Task 2: get_weather 核心逻辑（TDD）

**Files:**
- Modify: `weather_mcp/test_server.py`（完整测试）
- Modify: `weather_mcp/server.py:16-26`（实现 get_weather）

**Interfaces:**
- Consumes: Task 1 的项目骨架
- Produces: `get_weather(city: str) -> str` 函数，处理成功、空城市、404、网络错误、其他错误码五种情况

- [ ] **Step 1: 编写失败测试**

写入 `weather_mcp/test_server.py`（覆盖完整）：

```python
"""get_weather 工具的单元测试"""

from unittest.mock import patch, Mock

import httpx
import pytest

from server import get_weather


def test_get_weather_success():
    """正常查询返回天气文本"""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.text = "北京: ☀️ +25°C\n"
    with patch("server.httpx.get", return_value=mock_response):
        result = get_weather("北京")
        assert result == "北京: ☀️ +25°C"


def test_get_weather_empty_city():
    """空城市名返回提示"""
    result = get_weather("")
    assert result == "请提供城市名"


def test_get_weather_whitespace_city():
    """纯空格城市名返回提示"""
    result = get_weather("   ")
    assert result == "请提供城市名"


def test_get_weather_city_not_found():
    """404 返回城市未找到提示"""
    mock_response = Mock()
    mock_response.status_code = 404
    with patch("server.httpx.get", return_value=mock_response):
        result = get_weather("不存在的城市")
        assert result == "未找到城市：不存在的城市，请检查城市名"


def test_get_weather_network_error():
    """网络异常返回友好提示"""
    with patch("server.httpx.get", side_effect=httpx.ConnectError("连接失败")):
        result = get_weather("北京")
        assert result == "查询天气失败，请稍后重试"


def test_get_weather_other_error_code():
    """其他错误码返回错误码提示"""
    mock_response = Mock()
    mock_response.status_code = 500
    with patch("server.httpx.get", return_value=mock_response):
        result = get_weather("北京")
        assert result == "查询失败，错误码：500"
```

- [ ] **Step 2: 运行测试确认全部失败**

Run:
```bash
cd weather_mcp && python -m pytest test_server.py -v
```
Expected: 6 个测试，5 个 FAIL（get_weather 返回 None 而非预期字符串），1 个可能 PASS（空城市名测试，因为 `pass` 返回 None 不等于字符串所以也会 FAIL）。实际预期：全部 FAIL。

- [ ] **Step 3: 实现 get_weather**

修改 `weather_mcp/server.py`，替换 get_weather 函数（第 10-26 行）：

```python
"""Weather MCP Server - 提供天气查询工具"""

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")


def get_weather(city: str) -> str:
    """查询指定城市的实时天气。

    Args:
        city: 城市名，支持中英文（如 "北京"、"shanghai"、"New York"）

    Returns:
        天气信息文本
    """
    if not city or not city.strip():
        return "请提供城市名"

    url = f"https://wttr.in/{city}?format=3&lang=zh"
    try:
        response = httpx.get(url, timeout=10.0)
        if response.status_code == 200:
            return response.text.strip()
        elif response.status_code == 404:
            return f"未找到城市：{city}，请检查城市名"
        else:
            return f"查询失败，错误码：{response.status_code}"
    except httpx.HTTPError:
        return "查询天气失败，请稍后重试"


if __name__ == "__main__":
    mcp.run()
```

- [ ] **Step 4: 运行测试确认全部通过**

Run:
```bash
cd weather_mcp && python -m pytest test_server.py -v
```
Expected: 6 个测试全部 PASS

- [ ] **Step 5: 提交**

```bash
git add weather_mcp/server.py weather_mcp/test_server.py
git commit -m "feat: implement get_weather with full error handling and tests"
```

---

### Task 3: 注册为 MCP Tool

**Files:**
- Modify: `weather_mcp/server.py`（添加 `@mcp.tool()` 装饰器）

**Interfaces:**
- Consumes: Task 2 的 get_weather 函数
- Produces: 完整可运行的 MCP Server，get_weather 通过 MCP 协议可被调用

- [ ] **Step 1: 添加 @mcp.tool() 装饰器**

修改 `weather_mcp/server.py`，在 `def get_weather` 上方添加装饰器：

```python
"""Weather MCP Server - 提供天气查询工具"""

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")


@mcp.tool()
def get_weather(city: str) -> str:
    """查询指定城市的实时天气。

    Args:
        city: 城市名，支持中英文（如 "北京"、"shanghai"、"New York"）

    Returns:
        天气信息文本
    """
    if not city or not city.strip():
        return "请提供城市名"

    url = f"https://wttr.in/{city}?format=3&lang=zh"
    try:
        response = httpx.get(url, timeout=10.0)
        if response.status_code == 200:
            return response.text.strip()
        elif response.status_code == 404:
            return f"未找到城市：{city}，请检查城市名"
        else:
            return f"查询失败，错误码：{response.status_code}"
    except httpx.HTTPError:
        return "查询天气失败，请稍后重试"


if __name__ == "__main__":
    mcp.run()
```

- [ ] **Step 2: 验证装饰器不影响测试**

Run:
```bash
cd weather_mcp && python -m pytest test_server.py -v
```
Expected: 6 个测试全部 PASS（`@mcp.tool()` 不改变函数调用行为）

- [ ] **Step 3: 验证 MCP Server 可启动**

Run:
```bash
cd weather_mcp && python -c "from server import mcp; print(type(mcp).__name__); print('Server name:', mcp.name)"
```
Expected: 输出 `FastMCP` 和 `Server name: weather`

- [ ] **Step 4: 提交**

```bash
git add weather_mcp/server.py
git commit -m "feat: register get_weather as MCP tool via FastMCP decorator"
```

---

### Task 4: MCP Inspector 测试与文档

**Files:**
- Create: `weather_mcp/README.md`
- 无代码修改

**Interfaces:**
- Consumes: Task 3 的完整 MCP Server
- Produces: 使用文档、手动验证结果

- [ ] **Step 1: 用 MCP Inspector 测试**

Run:
```bash
cd weather_mcp && mcp dev server.py
```
Expected: 启动后终端显示一个本地 URL（如 `http://localhost:5173`），浏览器打开 MCP Inspector 界面。

在界面中：
1. 点击 "Connect" 连接 Server
2. 左侧应显示 `weather` Server
3. 在 Tools 列表中应显示 `get_weather`
4. 点击 `get_weather`，输入 city 参数（如 "Beijing"）
5. 点击 "Run Tool"
6. 右侧应返回天气文本结果

验证完成后按 Ctrl+C 停止 Inspector。

- [ ] **Step 2: 创建 README.md**

写入 `weather_mcp/README.md`：

```markdown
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
```

- [ ] **Step 3: 提交**

```bash
git add weather_mcp/README.md
git commit -m "docs: add README with setup and usage instructions"
```

---

## Self-Review

### 1. Spec 覆盖检查

| Spec 要求 | 对应 Task |
|-----------|----------|
| FastMCP Server 创建 | Task 1 Step 5 + Task 3 Step 1 |
| get_weather 工具 | Task 2 Step 3 + Task 3 Step 1 |
| 参数 Schema (city: str) | Task 2 Step 3（类型注解即 Schema） |
| 城市名非空校验 | Task 2 Step 1 test_get_weather_empty_city |
| 404 错误处理 | Task 2 Step 1 test_get_weather_city_not_found |
| 网络错误处理 | Task 2 Step 1 test_get_weather_network_error |
| 其他错误码处理 | Task 2 Step 1 test_get_weather_other_error_code |
| @mcp.tool() 注册 | Task 3 Step 1 |
| mcp.run() 入口 | Task 1 Step 5 |
| MCP Inspector 测试 | Task 4 Step 1 |
| Claude Desktop 配置 | Task 4 Step 2 README |
| requirements.txt | Task 1 Step 2 |
| README.md | Task 4 Step 2 |

无遗漏。

### 2. 占位符扫描

无 TBD、TODO、"implement later" 等。所有代码步骤包含完整代码。

### 3. 类型一致性

- `get_weather(city: str) -> str` 在 Task 1、2、3 中签名一致
- `mcp` 变量名在所有 Task 中一致
- `httpx.get` 在测试中 mock 路径为 `server.httpx.get`，与实现中的 `import httpx` + `httpx.get` 一致

无问题。
