"""环境注册表加载与校验。

单一权威来源：admin/_data/env_registry.json。
所有环境元数据（config 文件名、仓库 URL、分支、输出目录）从此读取，
代码不得硬编码这些值。部署 token 仍留在 .deploy_config_*.json。
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# qrcode_landing/admin/_data/env_registry.json
REGISTRY_PATH = Path(__file__).resolve().parent.parent / "admin" / "_data" / "env_registry.json"

REQUIRED_FIELDS = ("config_file", "repo_url", "branch", "output_dir", "deploy_config_file")

_CACHE: dict | None = None


class RegistryError(RuntimeError):
    """注册表加载/校验失败。"""


def load_registry(*, reload: bool = False) -> dict[str, Any]:
    """加载并校验环境注册表。校验失败抛 RegistryError，不回退默认。"""
    global _CACHE
    if _CACHE is not None and not reload:
        return _CACHE

    if not REGISTRY_PATH.exists():
        raise RegistryError(f"环境注册表不存在：{REGISTRY_PATH}（必须创建，不回退默认）")

    try:
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise RegistryError(f"环境注册表 JSON 解析失败：{REGISTRY_PATH}（{e}）") from e

    envs = data.get("environments")
    if not isinstance(envs, dict) or not envs:
        raise RegistryError(f"注册表缺少 environments 或为空：{REGISTRY_PATH}")

    for env_name, entry in envs.items():
        if not isinstance(entry, dict):
            raise RegistryError(f"环境 {env_name} 条目不是对象：{REGISTRY_PATH}")
        missing = [f for f in REQUIRED_FIELDS if not entry.get(f)]
        if missing:
            raise RegistryError(
                f"环境 {env_name} 缺少必填字段 {missing}：{REGISTRY_PATH}"
            )

    _CACHE = data
    return data


def list_envs() -> list[str]:
    """返回注册表中声明的环境名。"""
    return list(load_registry()["environments"].keys())


def get_env(env_name: str) -> dict[str, Any]:
    """返回指定环境的元数据。不存在则 RegistryError，不回退。"""
    envs = load_registry()["environments"]
    if env_name not in envs:
        raise RegistryError(
            f"环境 '{env_name}' 不在注册表中（可用：{list(envs.keys())}）"
        )
    return envs[env_name]


def is_valid_env(env_name: str) -> bool:
    """环境是否在注册表中声明。"""
    try:
        return env_name in load_registry()["environments"]
    except RegistryError:
        return False
