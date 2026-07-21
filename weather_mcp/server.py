"""Weather MCP Server - 提供天气查询工具"""

import httpx
from mcp.server.fastmcp import FastMCP
from urllib.parse import quote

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

    url = f"https://wttr.in/{quote(city)}?format=3&lang=zh"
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
