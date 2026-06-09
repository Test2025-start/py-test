"""Web 管理后台 — Flask 应用"""
import json
import os
import subprocess
import sys
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory

# 添加父目录到 path
sys.path.insert(0, str(Path(__file__).parent.parent))

from configurator import core
from admin.auth import (
    init_default_admin, authenticate, login_required, admin_required,
    get_all_users, create_user, update_user, delete_user
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "qrcode-landing-admin-secret-2026")

# 配置文件存储目录
DATA_DIR = Path(__file__).parent / "_data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = DATA_DIR / "current_config.json"

# 部署配置
DEPLOY_CONFIG_FILE = Path(__file__).parent / ".deploy_config.json"

# 初始化默认管理员
init_default_admin()


# ============ 配置持久化 ============

def _load_config() -> dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    return core.get_default_config()


def _save_config(cfg: dict):
    CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


def _load_deploy_config() -> dict:
    if DEPLOY_CONFIG_FILE.exists():
        return json.loads(DEPLOY_CONFIG_FILE.read_text(encoding="utf-8"))
    return {"repo_url": "", "branch": "gh-pages", "token": ""}


def _save_deploy_config(cfg: dict):
    DEPLOY_CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


# ============ 路由：认证 ============

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = authenticate(username, password)
        if user:
            session["user"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        flash("用户名或密码错误", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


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
                           user=session.get("user"), role=session.get("role"))


# ============ 路由：配置页面 ============

@app.route("/config/brand", methods=["GET", "POST"])
@login_required
def config_brand():
    config = _load_config()
    if request.method == "POST":
        brand = config.setdefault("brand", {})
        brand["name"] = _parse_i18n(request, "brand_name")
        brand["slogan"] = _parse_i18n(request, "brand_slogan")
        brand["primaryColor"] = request.form.get("primaryColor", "#C9A96E")
        brand["secondaryColor"] = request.form.get("secondaryColor", "#2D2D2D")
        brand["bgColor"] = request.form.get("bgColor", "#FFFFFF")
        brand["accentBg"] = request.form.get("accentBg", "#FAF8F5")
        _save_config(config)
        flash("品牌设置已保存", "success")
        return redirect(url_for("config_brand"))
    return render_template("brand.html", brand=config.get("brand", {}),
                           user=session.get("user"), role=session.get("role"))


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
                           user=session.get("user"), role=session.get("role"))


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
                           user=session.get("user"), role=session.get("role"))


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
                           user=session.get("user"), role=session.get("role"))


@app.route("/config/output", methods=["GET", "POST"])
@login_required
def config_output():
    if request.method == "POST":
        dc = {
            "repo_url": request.form.get("repo_url", "").strip(),
            "branch": request.form.get("branch", "gh-pages").strip(),
            "token": request.form.get("token", "").strip()
        }
        _save_deploy_config(dc)
        flash("部署设置已保存", "success")
        return redirect(url_for("config_output"))
    dc = _load_deploy_config()
    output_dir = str(Path.home() / "Desktop" / "my-website")
    return render_template("output.html", deploy=dc, output_dir=output_dir,
                           user=session.get("user"), role=session.get("role"))


# ============ 路由：生成 & 部署 ============

@app.route("/api/generate", methods=["POST"])
@login_required
def api_generate():
    data = request.get_json() or {}
    deploy = data.get("deploy", False)
    output_dir = data.get("output_dir", str(Path.home() / "Desktop" / "my-website"))

    config = _load_config()
    output_path = Path(output_dir)

    success, errors, warnings = core.generate_site(config, output_path)

    if not success:
        return jsonify({"ok": False, "errors": errors}), 400

    result = {"ok": True, "warnings": warnings, "output_dir": str(output_path)}

    if deploy:
        dc = _load_deploy_config()
        repo_url = dc.get("repo_url", "")
        token = dc.get("token", "")
        branch = dc.get("branch", "gh-pages")

        if not repo_url or not token:
            return jsonify({"ok": False, "errors": ["请先配置 GitHub 仓库 URL 和 Token"]}), 400

        # 拼接带 token 的 URL
        if token and repo_url.startswith("https://"):
            remote_url = repo_url.replace("https://", f"https://{token}@")
        else:
            remote_url = repo_url

        cwd = str(output_path)
        import re

        def _git(args):
            r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
            return r.returncode, r.stdout.strip(), r.stderr.strip()

        # git init
        git_dir = output_path / ".git"
        if not git_dir.exists():
            code, out, err = _git(["init"])
            if code != 0:
                return jsonify({"ok": False, "errors": [f"git init 失败: {err}"]}), 500

        # remote
        _git(["remote", "remove", "origin"])
        code, out, err = _git(["remote", "add", "origin", remote_url])
        if code != 0:
            return jsonify({"ok": False, "errors": [f"添加远程仓库失败: {err}"]}), 500

        # add + commit + push
        _git(["add", "-A"])
        _git(["commit", "-m", "Deploy: site update", "--allow-empty"])
        code, out, err = _git(["push", "-f", "origin", f"HEAD:{branch}"])

        if code != 0:
            if "Authentication" in err or "403" in err:
                err = "认证失败，请检查 GitHub Token"
            return jsonify({"ok": False, "errors": [f"推送失败: {err}"]}), 500

        result["deployed"] = True
        result["branch"] = branch

    return jsonify(result)


# ============ 路由：用户管理 ============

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
                           user=session.get("user"), role=session.get("role"))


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


# ============ 启动 ============

def main():
    print("\n" + "=" * 50)
    print("  QRCode 营销网站 — Web 管理后台")
    print("  http://localhost:5000")
    print("  默认账号: admin / admin123")
    print("=" * 50 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=False)


if __name__ == "__main__":
    main()
