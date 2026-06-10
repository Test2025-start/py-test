"""用户认证与权限管理（pbkdf2_hmac 安全升级版）"""
import hashlib
import json
import os
import secrets
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path
from typing import Optional

from flask import session, redirect, url_for

DATA_DIR = Path(__file__).parent / "_data"
USERS_FILE = DATA_DIR / "users.json"
SESSION_FILE = DATA_DIR / "sessions.json"


def _ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _hash_password(password: str) -> str:
    """使用 pbkdf2_hmac 加盐哈希密码"""
    salt = os.urandom(32)
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        100000  # 迭代次数
    )
    return salt.hex() + ':' + key.hex()


def _load_users() -> dict:
    _ensure_data_dir()
    if USERS_FILE.exists():
        return json.loads(USERS_FILE.read_text(encoding="utf-8"))
    return {}


def _save_users(users: dict):
    _ensure_data_dir()
    USERS_FILE.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")


def init_default_admin():
    """首次运行时创建默认管理员"""
    users = _load_users()
    if not users:
        users["admin"] = {
            "username": "admin",
            "password": _hash_password("admin123"),
            "role": "admin",
            "created_at": datetime.now().isoformat(),
            "created_by": "system"
        }
        _save_users(users)


def _verify_password(stored_password: str, provided_password: str) -> bool:
    """验证密码，兼容旧版 SHA-256 和新版 pbkdf2_hmac"""
    # 新版格式：salt_hex:key_hex
    if ':' in stored_password and len(stored_password.split(':')) == 2:
        try:
            salt_hex, key_hex = stored_password.split(':')
            salt = bytes.fromhex(salt_hex)
            key = bytes.fromhex(key_hex)
            new_key = hashlib.pbkdf2_hmac(
                'sha256',
                provided_password.encode('utf-8'),
                salt,
                100000
            )
            return new_key == key
        except (ValueError, TypeError):
            return False
    # 旧版兼容：纯 SHA-256
    return stored_password == hashlib.sha256(provided_password.encode()).hexdigest()


def authenticate(username: str, password: str) -> Optional[dict]:
    """验证用户，返回用户信息或 None"""
    users = _load_users()
    user = users.get(username)
    if user and _verify_password(user["password"], password):
        return {"username": username, "role": user["role"]}
    return None


def get_all_users() -> list[dict]:
    users = _load_users()
    result = []
    for u in users.values():
        result.append({
            "username": u["username"],
            "role": u["role"],
            "created_at": u.get("created_at", ""),
            "created_by": u.get("created_by", "")
        })
    return sorted(result, key=lambda x: x["username"])


def create_user(username: str, password: str, role: str, created_by: str) -> tuple[bool, str]:
    users = _load_users()
    if username in users:
        return False, f"用户 {username} 已存在"
    if role not in ("admin", "editor"):
        return False, "角色无效，必须是 admin 或 editor"
    users[username] = {
        "username": username,
        "password": _hash_password(password),
        "role": role,
        "created_at": datetime.now().isoformat(),
        "created_by": created_by
    }
    _save_users(users)
    return True, f"用户 {username} 创建成功"


def update_user(username: str, password: Optional[str], role: Optional[str]) -> tuple[bool, str]:
    users = _load_users()
    if username not in users:
        return False, f"用户 {username} 不存在"
    if password:
        if len(password) < 6:
            return False, "密码长度不能少于6位"
        users[username]["password"] = _hash_password(password)
    if role:
        if role not in ("admin", "editor"):
            return False, "角色无效"
        users[username]["role"] = role
    _save_users(users)
    return True, "更新成功"


def delete_user(username: str) -> tuple[bool, str]:
    users = _load_users()
    if username not in users:
        return False, f"用户 {username} 不存在"
    if username == "admin":
        return False, "不能删除默认管理员"
    del users[username]
    _save_users(users)
    return True, f"用户 {username} 已删除"


# ============ 装饰器 ============

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        if session.get("role") != "admin":
            return "需要管理员权限", 403
        return f(*args, **kwargs)
    return decorated
