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
