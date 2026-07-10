"""Web 管理后台 — Flask 应用 (环境隔离版)"""
import json
import logging
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory

# Token 加密支持
try:
    from cryptography.fernet import Fernet
    _CRYPTO_AVAILABLE = True
except ImportError:
    _CRYPTO_AVAILABLE = False

# 添加父目录到 path
sys.path.insert(0, str(Path(__file__).parent.parent))

from configurator import core
from admin.auth import (
    init_default_admin, authenticate, login_required, admin_required,
    get_all_users, create_user, update_user, delete_user
)
from shared.deploy import deploy_to_github, get_output_dir, get_changed_files_summary, deploy as deploy_site
from shared.env_registry import get_env, is_valid_env, list_envs, RegistryError

# ---- 日志配置 ----
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("admin")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or "qrcode-landing-admin-secret-2026"

# ---- 目录与配置 ----
# 项目根目录 (py-test/)
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_DIR = Path(__file__).parent / "_data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 部署配置目录（token 文件 .deploy_config_*.json 所在）
DEPLOY_CONFIG_DIR = DATA_DIR / "deploy"
DEPLOY_CONFIG_DIR.mkdir(parents=True, exist_ok=True)

# 环境元数据（config 文件名、仓库 URL、分支、输出目录）从 env_registry.json 读取，
# 不再硬编码 CONFIG_FILE_DEV/PROD 或 DEPLOY_CONFIG_DEV/PROD。见 shared.env_registry。

# 审计日志
AUDIT_LOG_FILE = DATA_DIR / "audit.log"

# 当前活跃环境（默认 DEV，安全优先）
CURRENT_ENV = {"env": "dev"}

# 初始化默认管理员
init_default_admin()


# ---- 工具函数 ----

def _get_config_path() -> Path:
    """根据当前环境返回配置文件路径（文件名从环境注册表读取）。"""
    env_entry = get_env(CURRENT_ENV["env"])
    return DATA_DIR / env_entry["config_file"]


def _get_deploy_config_path() -> Path:
    """根据当前环境返回部署配置文件路径（文件名从环境注册表读取）。"""
    env_entry = get_env(CURRENT_ENV["env"])
    return DEPLOY_CONFIG_DIR / env_entry["deploy_config_file"]


def _audit_log(action: str, details: str = ""):
    """记录审计日志"""
    entry = {
        "timestamp": datetime.now().isoformat(),
        "user": session.get("user", "unknown"),
        "env": CURRENT_ENV["env"],
        "action": action,
        "details": details
    }
    try:
        with open(AUDIT_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        logger.info("AUDIT: [%s] %s %s", CURRENT_ENV["env"], action, details)
    except Exception as e:
        logger.error("审计日志写入失败: %s", e)


# ---- Token 加密 ---- 

def _get_cipher() -> Fernet:
    """获取加密器（自动生成/加载密钥）"""
    if not _CRYPTO_AVAILABLE:
        raise RuntimeError("请安装 cryptography 库: pip install cryptography")
    key_file = DATA_DIR / ".encryption_key"
    if not key_file.exists():
        key = Fernet.generate_key()
        key_file.write_bytes(key)
    return Fernet(key_file.read_bytes())


def _encrypt_token(token: str) -> str:
    """加密 Token（如果 cryptography 不可用则明文存储并告警）"""
    if not token:
        return ""
    if not _CRYPTO_AVAILABLE:
        logger.warning("cryptography 未安装，Token 将以明文存储！")
        return "PLAIN:" + token
    try:
        return _get_cipher().encrypt(token.encode()).decode()
    except Exception as e:
        logger.error("Token 加密失败: %s", e)
        return "PLAIN:" + token


def _decrypt_token(encrypted: str) -> str:
    """解密 Token，兼容 PLAIN: 前缀的明文格式"""
    if not encrypted:
        return ""
    if encrypted.startswith("PLAIN:"):
        return encrypted[6:]
    if not _CRYPTO_AVAILABLE:
        return encrypted
    try:
        return _get_cipher().decrypt(encrypted.encode()).decode()
    except Exception:
        logger.warning("Token 解密失败，可能密钥已变更，请重新配置")
        return ""


# ============ 配置持久化（环境隔离） ============

def _load_config() -> dict:
    config_path = _get_config_path()
    env = CURRENT_ENV["env"]
    if config_path.exists():
        try:
            return json.loads(config_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            if env == "prod":
                # PROD 永不回退 DEFAULT_CONFIG：损坏即显式报错，不静默覆盖线上
                raise RuntimeError(
                    f"PROD 配置文件损坏，拒绝回退默认值：{config_path}（{e}）"
                ) from e
            logger.error("配置文件解析失败，DEV 回退默认值: %s", e)
            return core.get_default_config()
    # 文件不存在
    if env == "prod":
        # PROD 永不回退 DEFAULT_CONFIG：缺失即显式报错
        # （防止 "Your Brand" 默认值被部署覆盖线上 "LUXE Jewelry"）
        raise RuntimeError(
            f"PROD 配置文件缺失，拒绝回退默认值：{config_path}（须先创建 current_config_prod.json）"
        )
    logger.warning("DEV 配置文件缺失，回退默认值: %s", config_path)
    return core.get_default_config()


def _save_config(cfg: dict):
    config_path = _get_config_path()
    # 添加版本号和时间戳
    cfg["_meta"] = {
        "version": cfg.get("_meta", {}).get("version", 0) + 1,
        "updated_at": datetime.now().isoformat(),
        "updated_by": session.get("user", "unknown"),
        "env": CURRENT_ENV["env"]
    }
    # 保存当前配置
    config_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    # 保存版本历史
    _save_config_history(cfg)
    logger.info("配置已保存: %s (版本 %s)", config_path.name, cfg["_meta"]["version"])


def _save_config_history(cfg: dict):
    """保存配置版本历史（保留最近10个）"""
    try:
        history_dir = DATA_DIR / "config_history"
        history_dir.mkdir(parents=True, exist_ok=True)
        version = cfg["_meta"]["version"]
        env = CURRENT_ENV["env"]
        history_file = history_dir / f"v{version:04d}_{env}.json"
        # 保存时不包含 _meta 的循环引用
        history_file.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        # 清理旧版本（保留最近10个）
        env_files = sorted(history_dir.glob(f"*_{env}.json"))
        for old_file in env_files[:-10]:
            old_file.unlink()
    except Exception as e:
        logger.error("版本历史保存失败: %s", e)


def _load_deploy_config() -> dict:
    dc_path = _get_deploy_config_path()
    if dc_path.exists():
        try:
            raw = json.loads(dc_path.read_text(encoding="utf-8"))
            # 解密 Token
            if raw.get("token"):
                raw["token"] = _decrypt_token(raw["token"])
            return raw
        except json.JSONDecodeError:
            pass
    # 回退：从环境注册表取 repo_url/branch（token 为空，需用户在后台填入）
    env_entry = get_env(CURRENT_ENV["env"])
    return {"repo_url": env_entry["repo_url"],
            "branch": env_entry["branch"], "token": "", "subdir": ""}


def _save_deploy_config(cfg: dict):
    dc_path = _get_deploy_config_path()
    dc_path.parent.mkdir(parents=True, exist_ok=True)
    # 加密 Token 后存储
    storage_cfg = dict(cfg)
    if storage_cfg.get("token"):
        storage_cfg["token"] = _encrypt_token(storage_cfg["token"])
    dc_path.write_text(json.dumps(storage_cfg, ensure_ascii=False, indent=2), encoding="utf-8")


# ============ 环境管理 API ============

@app.route("/api/env/status")
@login_required
def api_env_status():
    """获取当前环境状态"""
    return jsonify({
        "env": CURRENT_ENV["env"],
        "config_file": str(_get_config_path().name),
    })


@app.route("/api/env/switch", methods=["POST"])
@login_required
def api_env_switch():
    """切换 DEV/PROD 环境"""
    data = request.get_json() or {}
    new_env = data.get("env", "")
    if not is_valid_env(new_env):
        return jsonify({"ok": False, "error": f"无效环境，请选择 {list_envs()}"}), 400
    old_env = CURRENT_ENV["env"]
    CURRENT_ENV["env"] = new_env
    _audit_log("env_switch", f"{old_env} → {new_env}")
    logger.info("环境切换: %s → %s", old_env, new_env)
    return jsonify({
        "ok": True,
        "env": new_env,
        "config_file": str(_get_config_path().name),
        "message": f"已切换到 {'DEV(开发)' if new_env == 'dev' else 'PROD(生产)'} 环境"
    })


# ============ 路由：认证 ============

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            user = authenticate(username, password)
            if user:
                session["user"] = user["username"]
                session["role"] = user["role"]
                return redirect(url_for("dashboard"))
            flash("用户名或密码错误", "error")
        except Exception as e:
            import traceback
            return f"<pre>LOGIN ERROR:\n{traceback.format_exc()}</pre>", 500
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ============ SPA 认证 API ============

@app.route("/api/login", methods=["POST"])
def api_login():
    """SPA 登录接口，返回 JSON"""
    try:
        data = request.get_json() or {}
        username = data.get("username", "").strip()
        password = data.get("password", "")
        user = authenticate(username, password)
        if user:
            session["user"] = user["username"]
            session["role"] = user["role"]
            _audit_log("login", f"SPA 登录: {username}")
            return jsonify({
                "ok": True,
                "user": {"username": user["username"], "role": user["role"]},
                "env": CURRENT_ENV["env"]
            })
        return jsonify({"ok": False, "error": "用户名或密码错误"}), 401
    except Exception as e:
        import traceback
        return jsonify({"ok": False, "error": f"Server Error: {e}", "traceback": traceback.format_exc()}), 500


@app.route("/api/session")
def api_session():
    """获取当前会话状态（供 SPA 初始化时检查）"""
    if "user" in session:
        return jsonify({
            "ok": True,
            "authenticated": True,
            "user": {"username": session["user"], "role": session.get("role")},
            "env": CURRENT_ENV["env"]
        })
    return jsonify({"ok": True, "authenticated": False})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    """SPA 登出接口"""
    _audit_log("logout", f"SPA 登出: {session.get('user', 'unknown')}")
    session.clear()
    return jsonify({"ok": True})


# ============ SPA 配置数据 API ============

@app.route("/api/config")
@login_required
def api_get_config():
    """获取完整配置（供 SPA 使用）"""
    config = _load_config()
    return jsonify({
        "ok": True,
        "config": config,
        "env": CURRENT_ENV["env"]
    })


# ============ 在线预览 ============

@app.route("/preview")
@login_required
def preview():
    """在线预览已生成站点"""
    preview_url = request.args.get("url", "")
    return render_template("preview.html",
                           preview_url=preview_url,
                           user=session.get("user"), role=session.get("role"),
                           current_env=CURRENT_ENV["env"])


# ============ 图片上传 ============

UPLOAD_DIR = DATA_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.ico', '.bmp'}

@app.route("/api/upload", methods=["POST"])
@login_required
def api_upload():
    """上传图片，返回访问URL"""
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify({"ok": False, "error": "未选择文件"}), 400
    ext = Path(f.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"ok": False, "error": f"不支持的文件格式: {ext}"}), 400
    # 生成唯一文件名
    import uuid
    safe_name = f"{uuid.uuid4().hex[:10]}{ext}"
    save_path = UPLOAD_DIR / safe_name
    f.save(str(save_path))
    url = f"/uploads/{safe_name}"
    logger.info("图片上传成功: %s → %s", f.filename, save_path)
    return jsonify({"ok": True, "url": url, "filename": safe_name})


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    """访问上传的图片"""
    return send_from_directory(str(UPLOAD_DIR), filename)


# ============ 静态文件服务 ============

@app.route("/app")
def spa_app():
    """SPA 管理后台入口（自带登录，无需 @login_required）"""
    return send_from_directory(
        Path(__file__).parent / "static", "index.html"
    )


@app.route("/app/<path:filename>")
def spa_static(filename):
    """SPA 静态资源"""
    return send_from_directory(
        Path(__file__).parent / "static", filename
    )


# ============ 路由：仪表盘 ============

@app.route("/")
@login_required
def dashboard():
    config = _load_config()
    brand = config.get("brand", {})
    products = config.get("products", [])
    contact = config.get("contact", {})
    return render_template("dashboard.html",
                           brand=brand, products=products, contact=contact,
                           user=session.get("user"), role=session.get("role"),
                           current_env=CURRENT_ENV["env"])


# ============ 路由：配置页面 ============

@app.route("/config/brand", methods=["GET", "POST"])
@login_required
def config_brand():
    try:
        config = _load_config()
        if request.method == "POST":
            brand = config.setdefault("brand", {})
            brand["name"] = _parse_i18n(request, "brand_name")
            brand["slogan"] = _parse_i18n(request, "brand_slogan")
            brand["primaryColor"] = request.form.get("primaryColor", "#C9A96E")
            brand["secondaryColor"] = request.form.get("secondaryColor", "#2D2D2D")
            brand["bgColor"] = request.form.get("bgColor", "#FFFFFF")
            brand["accentBg"] = request.form.get("accentBg", "#FAF8F5")
            brand["logo"] = request.form.get("brand_logo", "")
            _save_config(config)
            flash("品牌设置已保存", "success")
            return redirect(url_for("config_brand"))
        return render_template("brand.html", brand=config.get("brand", {}),
                               user=session.get("user"), role=session.get("role"),
                               current_env=CURRENT_ENV["env"])
    except Exception as e:
        import traceback
        return f"<pre>BRAND ERROR:\n{traceback.format_exc()}</pre>", 500


@app.route("/config/products", methods=["GET", "POST"])
@login_required
def config_products():
    config = _load_config()
    if request.method == "POST":
        action = request.form.get("action", "")
        if action == "save_products":
            # 分类
            cats = [c.strip() for c in request.form.get("categories", "").split(",") if c.strip()]
            config["productCategories"] = [{"en": c, "zh": c} for c in cats] if cats else [{"en": "All", "zh": "全部"}]
            config["productsMeta"] = {
                "title": _parse_i18n(request, "products_title")
            }
            _save_config(config)
            flash("产品设置已保存", "success")
        elif action == "add_product":
            p = {
                "name": _parse_i18n(request, "new_product_name"),
                "category": _parse_i18n(request, "new_product_category"),
                "price": request.form.get("new_product_price", ""),
                "image": request.form.get("new_product_image", ""),
                "description": _parse_i18n(request, "new_product_description")
            }
            config.setdefault("products", []).append(p)
            _save_config(config)
            flash("产品已添加", "success")
        elif action == "delete_product":
            idx = int(request.form.get("index", -1))
            if 0 <= idx < len(config.get("products", [])):
                config["products"].pop(idx)
                _save_config(config)
                flash("产品已删除", "success")
        return redirect(url_for("config_products"))

    products = config.get("products", [])
    categories = config.get("productCategories", [])
    products_meta = config.get("productsMeta", {})
    return render_template("products.html",
                           products=products, categories=categories,
                           products_meta=products_meta,
                           user=session.get("user"), role=session.get("role"),
                           current_env=CURRENT_ENV["env"])


@app.route("/config/pages", methods=["GET", "POST"])
@login_required
def config_pages():
    config = _load_config()
    if request.method == "POST":
        action = request.form.get("action", "")
        if action == "save_hero":
            hero = config.setdefault("hero", {})
            hero["title"] = _parse_i18n(request, "hero_title")
            hero["subtitle"] = _parse_i18n(request, "hero_subtitle")
            hero["ctaText"] = _parse_i18n(request, "hero_ctaText")
            hero["ctaLink"] = request.form.get("hero_ctaLink", "#products")
            hero["image"] = request.form.get("hero_image", "")
        elif action == "save_about":
            about = config.setdefault("about", {})
            about["title"] = _parse_i18n(request, "about_title")
            about["image"] = request.form.get("about_image", "")
            paras_en = request.form.get("about_paragraphs_en", "")
            paras_zh = request.form.get("about_paragraphs_zh", "")
            paragraphs = []
            en_lines = [l.strip() for l in paras_en.split("\n") if l.strip()]
            zh_lines = [l.strip() for l in paras_zh.split("\n") if l.strip()]
            for i in range(max(len(en_lines), len(zh_lines))):
                p = {}
                if i < len(en_lines): p["en"] = en_lines[i]
                if i < len(zh_lines): p["zh"] = zh_lines[i]
                if p:
                    paragraphs.append(p)
            about["paragraphs"] = paragraphs
        elif action == "save_seo":
            seo = config.setdefault("seo", {})
            seo["title"] = _parse_i18n(request, "seo_title")
            seo["description"] = _parse_i18n(request, "seo_description")
            seo["keywords"] = request.form.get("seo_keywords", "")
            seo["ogImage"] = request.form.get("seo_ogImage", "")
            seo["favicon"] = request.form.get("seo_favicon", "")
        elif action == "save_nav":
            config["navigation"] = json.loads(request.form.get("nav_json", "[]"))
        elif action == "save_i18n":
            config["i18n"] = {
                "defaultLanguage": request.form.get("i18n_default", "en"),
                "languages": [l.strip() for l in request.form.get("i18n_langs", "en,zh").split(",") if l.strip()]
            }
        _save_config(config)
        flash("页面设置已保存", "success")
        return redirect(url_for("config_pages"))

    return render_template("pages.html",
                           hero=config.get("hero", {}),
                           about=config.get("about", {}),
                           seo=config.get("seo", {}),
                           nav=config.get("navigation", []),
                           i18n=config.get("i18n", {}),
                           user=session.get("user"), role=session.get("role"),
                           current_env=CURRENT_ENV["env"])


@app.route("/config/contact", methods=["GET", "POST"])
@login_required
def config_contact():
    config = _load_config()
    if request.method == "POST":
        contact = config.setdefault("contact", {})

        # 微信
        wechat = contact.setdefault("wechat", {})
        wechat["enabled"] = request.form.get("wechat_enabled") == "on"
        wechat["qrImage"] = request.form.get("wechat_qrImage", "")
        wechat["label"] = _parse_i18n(request, "wechat_label")
        wechat["hint"] = _parse_i18n(request, "wechat_hint")
        wechat["modalTitle"] = _parse_i18n(request, "wechat_modalTitle")
        wechat["modalHint"] = _parse_i18n(request, "wechat_modalHint")

        # WhatsApp
        wa = contact.setdefault("whatsapp", {})
        wa["enabled"] = request.form.get("whatsapp_enabled") == "on"
        wa["phone"] = request.form.get("whatsapp_phone", "")
        wa["message"] = _parse_i18n(request, "whatsapp_message")
        wa["qrImage"] = request.form.get("whatsapp_qrImage", "")
        wa["label"] = _parse_i18n(request, "whatsapp_label")
        wa["hint"] = _parse_i18n(request, "whatsapp_hint")
        wa["modalTitle"] = _parse_i18n(request, "whatsapp_modalTitle")
        wa["modalHint"] = _parse_i18n(request, "whatsapp_modalHint")

        # 网站
        ws = contact.setdefault("website", {})
        ws["enabled"] = request.form.get("website_enabled") == "on"
        ws["url"] = request.form.get("website_url", "")
        ws["label"] = _parse_i18n(request, "website_label")
        ws["openNewTab"] = request.form.get("website_openNewTab") == "on"

        # 邮箱
        em = contact.setdefault("email", {})
        em["enabled"] = request.form.get("email_enabled") == "on"
        em["address"] = request.form.get("email_address", "")
        em["label"] = _parse_i18n(request, "email_label")

        # 站点 QR
        sqr = contact.setdefault("siteQR", {})
        sqr["enabled"] = request.form.get("siteqr_enabled") == "on"
        sqr["url"] = request.form.get("siteqr_url", "")
        sqr["label"] = _parse_i18n(request, "siteqr_label")
        sqr["hint"] = _parse_i18n(request, "siteqr_hint")
        sqr["showOnPage"] = request.form.get("siteqr_showOnPage") == "on"
        sqr["qrImage"] = request.form.get("siteqr_qrImage", "")

        _save_config(config)
        flash("联系设置已保存", "success")
        return redirect(url_for("config_contact"))

    return render_template("contact.html",
                           contact=config.get("contact", {}),
                           user=session.get("user"), role=session.get("role"),
                           current_env=CURRENT_ENV["env"])


@app.route("/config/output", methods=["GET", "POST"])
@login_required
def config_output():
    if request.method == "POST":
        dc = {
            "repo_url": request.form.get("repo_url", "").strip(),
            "branch": request.form.get("branch", "gh-pages").strip(),
            "token": request.form.get("token", "").strip(),
            "subdir": request.form.get("subdir", "site-dev" if CURRENT_ENV["env"] == "dev" else "").strip()
        }
        _save_deploy_config(dc)
        flash("部署设置已保存", "success")
        return redirect(url_for("config_output"))
    dc = _load_deploy_config()
    output_dir = get_output_dir(CURRENT_ENV["env"])
    return render_template("output.html", deploy=dc, output_dir=str(output_dir),
                           user=session.get("user"), role=session.get("role"),
                           current_env=CURRENT_ENV["env"])


# ============ 路由：生成 & 部署（环境隔离） ============

def _resolve_upload_paths(cfg: dict) -> dict:
    """将 /uploads/ 相对路径转为服务器绝对路径，让 process_assets 能找到文件"""
    import copy
    c = copy.deepcopy(cfg)
    def walk(obj):
        if isinstance(obj, dict): return {k: walk(v) for k, v in obj.items()}
        elif isinstance(obj, list): return [walk(v) for v in obj]
        elif isinstance(obj, str) and obj.startswith('/uploads/'):
            return str(UPLOAD_DIR / obj.replace('/uploads/', ''))
        return obj
    return walk(c)


@app.route("/api/generate", methods=["POST"])
@login_required
def api_generate():
    """生成网站 + 可选部署（根据当前环境选择目标）"""
    from shared.config_merge import merge_configs, detect_conflicts

    data = request.get_json() or {}
    deploy = data.get("deploy", False)
    force_merge = data.get("force_merge", False)
    output_dir = data.get("output_dir", str(PROJECT_ROOT / "output"))

    config = _load_config()
    dc = _load_deploy_config()
    subdir = dc.get("subdir", "")

    # 部署时检测冲突并合并配置
    if deploy and dc.get("repo_url"):
        from shared.config_merge import load_remote_config
        import re
        m = re.match(r'https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?$', dc["repo_url"])
        if m:
            remote_url = f"https://{m.group(1)}.github.io/{m.group(2)}/config.js"
            remote_config = load_remote_config(remote_url)
            if remote_config:
                conflicts = detect_conflicts(config, remote_config)
                if conflicts and not force_merge:
                    return jsonify({
                        "ok": False,
                        "error": "conflict",
                        "conflicts": conflicts[:10],  # 最多返回10个
                        "message": f"检测到 {len(conflicts)} 处配置冲突，请确认后使用 force_merge=true 重试"
                    }), 409
                # 合并配置
                config = merge_configs(config, remote_config)
                _save_config(config)
                logger.info("已合并远程配置")

    config = _resolve_upload_paths(config)

    # 构建输出路径（DEV 时放入子目录）
    output_path = Path(output_dir)
    if subdir:
        output_path = output_path / subdir

    success, errors, warnings = core.generate_site(config, output_path)

    if not success:
        return jsonify({"ok": False, "errors": errors}), 400

    result = {
        "ok": True,
        "warnings": warnings,
        "output_dir": str(output_path),
        "env": CURRENT_ENV["env"]
    }

    if deploy:
        confirm_prod = data.get("confirm_prod", False)
        deploy_ok, deploy_msg = deploy_site(
            CURRENT_ENV["env"], confirm=confirm_prod, output_dir=str(output_path)
        )
        if not deploy_ok:
            return jsonify({"ok": False, "errors": [f"部署失败: {deploy_msg}"]}), 500

        deploy_url = get_env(CURRENT_ENV["env"]).get("site_url", "")
        result["deployed"] = True
        result["branch"] = dc.get("branch", "gh-pages")
        result["deploy_url"] = deploy_url
        _audit_log("deploy", f"部署到 {CURRENT_ENV['env']}: {deploy_url} | {deploy_msg}")

    return jsonify(result)


@app.route("/api/changed-files")
@login_required
def api_changed_files():
    """获取将要变更的文件列表（用于部署前预览）"""
    output_dir = str(PROJECT_ROOT / "output")
    dc = _load_deploy_config()
    subdir = dc.get("subdir", "")
    output_path = Path(output_dir)
    if subdir:
        output_path = output_path / subdir

    changed = get_changed_files_summary(output_path, subdir)
    return jsonify({
        "ok": True,
        "changed_files": changed,
        "count": len(changed)
    })


@app.route("/api/deploy-prod", methods=["POST"])
@admin_required
def api_deploy_prod():
    """PROD 环境部署（需要二次确认）"""
    data = request.get_json() or {}
    confirm = data.get("confirm", False)
    reason = data.get("reason", "").strip()

    # PROD 二次确认
    if not confirm:
        return jsonify({"ok": False, "error": "PROD 部署需要二次确认"}), 400
    if not reason:
        return jsonify({"ok": False, "error": "请填写发布理由"}), 400

    # 切换到 PROD 环境
    old_env = CURRENT_ENV["env"]
    CURRENT_ENV["env"] = "prod"

    try:
        config = _resolve_upload_paths(_load_config())
        dc = _load_deploy_config()
        subdir = dc.get("subdir", "")

        output_path = PROJECT_ROOT / "output" / "site-prod"
        if subdir:
            output_path = output_path / subdir

        success, errors, warnings = core.generate_site(config, output_path)
        if not success:
            CURRENT_ENV["env"] = old_env
            return jsonify({"ok": False, "errors": errors}), 400

        deploy_ok, deploy_msg = deploy_site(
            "prod", confirm=True, output_dir=str(output_path)
        )
        if not deploy_ok:
            CURRENT_ENV["env"] = old_env
            return jsonify({"ok": False, "errors": [f"部署失败: {deploy_msg}"]}), 500

        deploy_url = get_env("prod").get("site_url", "")
        _audit_log("deploy_prod", f"原因: {reason} | URL: {deploy_url} | {deploy_msg}")

        return jsonify({
            "ok": True,
            "warnings": warnings,
            "deployed": True,
            "deploy_url": deploy_url,
            "message": f"✅ PROD 发布成功！访问: {deploy_url}"
        })

    finally:
        # 恢复原环境（如果原来是 dev）
        CURRENT_ENV["env"] = old_env




# ============ 路由：配置版本历史 ============

@app.route("/api/config/history")
@login_required
def api_config_history():
    """获取配置版本历史"""
    history_dir = DATA_DIR / "config_history"
    if not history_dir.exists():
        return jsonify({"versions": []})

    env = CURRENT_ENV["env"]
    env_files = sorted(history_dir.glob(f"*_{env}.json"), reverse=True)

    versions = []
    for f in env_files[:20]:  # 最多返回20个
        try:
            cfg = json.loads(f.read_text(encoding="utf-8"))
            meta = cfg.get("_meta", {})
            versions.append({
                "version": meta.get("version", 0),
                "filename": f.name,
                "updated_at": meta.get("updated_at", ""),
                "updated_by": meta.get("updated_by", ""),
                "env": env
            })
        except Exception:
            pass

    return jsonify({"versions": versions, "env": env})


@app.route("/api/config/rollback", methods=["POST"])
@admin_required
def api_config_rollback():
    """回滚到指定版本"""
    data = request.get_json() or {}
    target_version = data.get("version")
    if target_version is None:
        return jsonify({"ok": False, "error": "请指定目标版本号"}), 400

    env = CURRENT_ENV["env"]
    history_dir = DATA_DIR / "config_history"
    target_file = history_dir / f"v{int(target_version):04d}_{env}.json"

    if not target_file.exists():
        return jsonify({"ok": False, "error": f"版本 v{target_version} 不存在"}), 404

    try:
        cfg = json.loads(target_file.read_text(encoding="utf-8"))
        # 更新元信息
        old_version = cfg.get("_meta", {}).get("version", 0)
        cfg["_meta"] = {
            "version": (cfg.get("_meta", {}).get("version", 0) or 0),
            "updated_at": datetime.now().isoformat(),
            "updated_by": session.get("user", "unknown"),
            "env": env,
            "rolled_back_from": old_version
        }
        _save_config(cfg)
        _audit_log("rollback", f"回滚到 v{target_version} (env: {env})")
        return jsonify({
            "ok": True,
            "message": f"已回滚到版本 v{target_version}",
            "new_version": cfg["_meta"]["version"]
        })
    except Exception as e:
        logger.exception("回滚失败")
        return jsonify({"ok": False, "error": f"回滚失败: {e}"}), 500

@app.route("/api/product/image", methods=["POST"])
@login_required
def api_product_image():
    """更新单个产品图片"""
    data = request.get_json() or {}
    idx = data.get("index", -1)
    image_url = data.get("image", "")
    config = _load_config()
    products = config.get("products", [])
    if not isinstance(idx, int) or idx < 0 or idx >= len(products):
        return jsonify({"ok": False, "error": f"产品索引无效: {idx}"}), 400
    products[idx]["image"] = image_url
    _save_config(config)
    _audit_log("product_image", f"产品 #{idx+1} 图片更新")
    return jsonify({"ok": True, "index": idx, "image": image_url})


@app.route("/api/users")
@admin_required
def api_users():
    """获取用户列表 (JSON)"""
    users = get_all_users()
    return jsonify({"ok": True, "users": users})


@app.route("/admin/users", methods=["GET", "POST"])
@admin_required
def admin_users():
    if request.method == "POST":
        action = request.form.get("action", "")
        username = request.form.get("username", "").strip()

        if action == "create":
            password = request.form.get("password", "")
            role = request.form.get("role", "editor")
            ok, msg = create_user(username, password, role, session.get("user"))
            flash(msg, "success" if ok else "error")
        elif action == "update":
            password = request.form.get("password") or None
            role = request.form.get("role") or None
            ok, msg = update_user(username, password, role)
            flash(msg, "success" if ok else "error")
        elif action == "delete":
            ok, msg = delete_user(username)
            flash(msg, "success" if ok else "error")

        return redirect(url_for("admin_users"))

    users = get_all_users()
    return render_template("users.html", users=users,
                           user=session.get("user"), role=session.get("role"),
                           current_env=CURRENT_ENV["env"])


# ============ 辅助 ============

def _parse_i18n(req, field: str):
    """从表单解析多语言值，格式: field_en, field_zh"""
    val_en = req.form.get(f"{field}_en", "").strip()
    val_zh = req.form.get(f"{field}_zh", "").strip()
    if val_en and val_zh:
        return {"en": val_en, "zh": val_zh}
    if val_en:
        return val_en
    if val_zh:
        return val_zh
    return ""


@app.template_filter('i18n_val')
def i18n_val(val, lang="zh"):
    if isinstance(val, dict):
        return val.get(lang, val.get("en", ""))
    return val or ""


@app.template_filter('i18n_input')
def i18n_input(val, lang="zh"):
    if isinstance(val, dict):
        return val.get(lang, "")
    return val or ""

# 同时注册为全局函数（模板中 {{ i18n_input(x, 'en') }} 语法需要）
app.add_template_global(i18n_val, 'i18n_val')
app.add_template_global(i18n_input, 'i18n_input')


# ============ 启动 ============

def main():
    print("\n" + "=" * 55)
    print("  QRCode 营销网站 — Web 管理后台 (环境隔离版)")
    print("  http://localhost:5000")
    print("  默认账号: admin / admin123")
    env_label = "[DEV]" if CURRENT_ENV["env"] == "dev" else "[PROD]"
    print(f"  当前环境: {env_label}")
    print("=" * 55 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=False)


if __name__ == "__main__":
    main()
