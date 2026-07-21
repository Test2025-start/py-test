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
