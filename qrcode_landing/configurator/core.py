"""核心业务逻辑：配置校验、资源处理、网站生成"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shutil
from pathlib import Path
from typing import Any

logger = logging.getLogger("configurator")

try:
    from PIL import Image
except ImportError:
    Image = None

try:
    import qrcode
    from qrcode.image.pil import PilImage
except ImportError:
    qrcode = None


def get_template_dir() -> Path:
    """获取模板目录路径（兼容开发模式和 PyInstaller 打包模式）"""
    import sys
    if getattr(sys, 'frozen', False):
        return Path(sys._MEIPASS) / "template"
    return Path(__file__).parent.parent / "template"


def validate_config(config: dict) -> list[str]:
    """校验配置，返回错误列表"""
    errors: list[str] = []

    if not isinstance(config, dict):
        return ["配置必须是 JSON 对象"]

    brand = config.get("brand", {})
    if not brand.get("name"):
        errors.append("品牌名称不能为空")

    # 产品校验
    products = config.get("products", [])
    if not isinstance(products, list):
        errors.append("products 必须是数组")
    else:
        for i, p in enumerate(products):
            if not isinstance(p, dict):
                errors.append(f"产品 #{i+1} 必须是对象")
                continue
            if not p.get("name"):
                errors.append(f"产品 #{i+1}: 名称不能为空")
            if not p.get("category"):
                errors.append(f"产品 #{i+1}: 分类不能为空")

    # WhatsApp 号码校验
    contact = config.get("contact", {})
    wa = contact.get("whatsapp", {})
    if wa.get("enabled"):
        phone = (wa.get("phone") or "").replace("+", "").replace(" ", "").replace("-", "")
        if not phone:
            errors.append("WhatsApp 号码不能为空")
        elif not re.match(r'^\d{7,15}$', phone):
            errors.append(f"WhatsApp 号码格式无效: {phone}")

    # 网站 URL 校验
    website = contact.get("website", {})
    if website.get("enabled"):
        url = website.get("url", "")
        if url and not re.match(r'^https?://', url):
            errors.append(f"网站 URL 必须以 http:// 或 https:// 开头: {url}")

    return errors


def validate_image(path: str | Path) -> bool:
    """校验是否为有效图片（支持 SVG / PNG / JPG 等）"""
    path = Path(path) if not isinstance(path, Path) else path
    if not path.is_file():
        return False
    # SVG 文件直接通过校验
    if path.suffix.lower() == '.svg':
        return True
    if Image is None:
        return True
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except Exception:
        # PIL 无法识别（如 SVG），只要文件存在即通过
        return True


def process_assets(config: dict, output_dir: Path) -> list[str]:
    """处理资源文件，返回警告列表"""
    warnings: list[str] = []
    output_dir = Path(output_dir)
    images_dir = output_dir / "assets" / "images"
    qrcodes_dir = output_dir / "assets" / "qrcodes"

    # 创建目录
    images_dir.mkdir(parents=True, exist_ok=True)
    qrcodes_dir.mkdir(parents=True, exist_ok=True)

    def safe_copy(src: str, dest: Path, label: str) -> bool:
        """安全复制文件"""
        src_path = Path(src)
        if not src_path.exists():
            warnings.append(f"{label}: 文件不存在 - {src}")
            logger.warning("%s: 文件不存在 - %s", label, src)
            return False
        if not validate_image(src_path):
            warnings.append(f"{label}: 不是有效的图片文件 - {src}")
            logger.warning("%s: 不是有效的图片 - %s", label, src)
            return False
        try:
            shutil.copy2(src_path, dest)
            logger.info("%s: 复制成功 → %s", label, dest)
            return True
        except Exception as e:
            warnings.append(f"{label}: 复制失败 - {e}")
            logger.error("%s: 复制失败 - %s", label, e)
            return False

    # Logo
    brand = config.get("brand", {})
    if brand.get("logo"):
        ext = Path(brand["logo"]).suffix or ".png"
        safe_copy(brand["logo"], images_dir / ("logo" + ext), "Logo")

    # Hero
    hero = config.get("hero", {})
    if hero.get("image"):
        ext = Path(hero["image"]).suffix or ".jpg"
        safe_copy(hero["image"], images_dir / ("hero" + ext), "Hero 图片")

    # 产品图片（使用 MD5 前8位命名，避免序号硬编码导致图片断裂）
    products = config.get("products", [])
    for i, p in enumerate(products):
        if p.get("image"):
            ext = Path(p["image"]).suffix or ".jpg"
            # 用图片路径的 MD5 前8位生成稳定文件名
            img_hash = hashlib.md5(p["image"].encode()).hexdigest()[:8]
            safe_copy(p["image"], images_dir / f"product_{img_hash}{ext}", f"产品图 #{i+1}")

    # 关于图片
    about = config.get("about", {})
    if about.get("image"):
        ext = Path(about["image"]).suffix or ".jpg"
        safe_copy(about["image"], images_dir / ("about" + ext), "关于图片")

    # Favicon
    seo = config.get("seo", {})
    if seo.get("favicon"):
        ext = Path(seo["favicon"]).suffix or ".ico"
        safe_copy(seo["favicon"], images_dir / ("favicon" + ext), "Favicon")

    # OG Image
    if seo.get("ogImage"):
        ext = Path(seo["ogImage"]).suffix or ".jpg"
        safe_copy(seo["ogImage"], images_dir / ("og-image" + ext), "OG Image")

    # 微信 QR
    contact = config.get("contact", {})
    wechat = contact.get("wechat", {})
    if wechat.get("enabled") and wechat.get("qrImage"):
        safe_copy(wechat["qrImage"], qrcodes_dir / "wechat-qr.png", "微信二维码")

    # WhatsApp QR — 自动生成或手动复制
    whatsapp = contact.get("whatsapp", {})
    if whatsapp.get("enabled"):
        wa_qr_dest = qrcodes_dir / "whatsapp-qr.png"
        if whatsapp.get("qrImage") and Path(whatsapp["qrImage"]).exists():
            safe_copy(whatsapp["qrImage"], wa_qr_dest, "WhatsApp 二维码")
        else:
            phone = (whatsapp.get("phone") or "").replace("+", "").replace(" ", "").replace("-", "")
            message = whatsapp.get("message", "")
            try:
                generate_whatsapp_qr(phone, message, wa_qr_dest)
            except Exception as e:
                warnings.append(f"WhatsApp 二维码生成失败: {e}")

    # 网站入口二维码 — 如果配置了 siteQR.url，自动生成
    site_qr = contact.get("siteQR", {})
    if site_qr.get("enabled") and site_qr.get("url"):
        site_qr_dest = qrcodes_dir / "site-qr.png"
        # 如果用户提供了自定义图片则复制，否则自动生成
        if site_qr.get("qrImage") and Path(site_qr["qrImage"]).exists():
            safe_copy(site_qr["qrImage"], site_qr_dest, "网站入口二维码")
        else:
            try:
                generate_site_qr(site_qr["url"], site_qr_dest)
            except Exception as e:
                warnings.append(f"网站入口二维码生成失败: {e}")

    return warnings


def _make_qr(data: str, output_path: Path) -> None:
    """通用二维码生成"""
    if qrcode is None:
        raise RuntimeError("请安装 qrcode 库: pip install qrcode[pil]")

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path))


def generate_whatsapp_qr(phone: str, message: str, output_path: Path) -> None:
    """生成 WhatsApp 二维码"""
    url = f"https://wa.me/{phone}"
    if message:
        url += f"?text={message}"
    _make_qr(url, output_path)


def generate_site_qr(url: str, output_path: Path) -> None:
    """生成网站入口二维码"""
    _make_qr(url, output_path)


def generate_config_js(config: dict, output_dir: Path) -> None:
    """生成 config.js 文件"""
    # 调整配置中的资源路径为相对路径
    adjusted = _adjust_config_paths(config)
    js_content = "window.SITE_CONFIG = " + json.dumps(adjusted, ensure_ascii=False, indent=2) + ";"
    config_path = output_dir / "config.js"
    config_path.write_text(js_content, encoding="utf-8")


def _adjust_config_paths(config: dict) -> dict:
    """将配置中的路径调整为相对路径（assets/...）"""
    import copy
    c = copy.deepcopy(config)

    def to_asset(path: str, target: str) -> str:
        """将绝对路径转为 assets 相对路径"""
        if not path:
            return path
        orig = Path(path)
        return f"assets/{target}/{orig.name}"

    brand = c.get("brand", {})
    if brand.get("logo"):
        brand["logo"] = to_asset(brand["logo"], "images")

    hero = c.get("hero", {})
    if hero.get("image"):
        hero["image"] = to_asset(hero["image"], "images")

    products = c.get("products", [])
    for i, p in enumerate(products):
        if p.get("image"):
            orig = Path(p["image"])
            # 使用 MD5 前8位（与 process_assets 保持一致）
            img_hash = hashlib.md5(p["image"].encode()).hexdigest()[:8]
            p["image"] = f"assets/images/product_{img_hash}{orig.suffix}"

    about = c.get("about", {})
    if about.get("image"):
        about["image"] = to_asset(about["image"], "images")

    contact = c.get("contact", {})
    if contact.get("wechat", {}).get("qrImage"):
        contact["wechat"]["qrImage"] = "assets/qrcodes/wechat-qr.png"
    if contact.get("whatsapp", {}).get("enabled"):
        contact["whatsapp"]["qrImage"] = "assets/qrcodes/whatsapp-qr.png"
    if contact.get("siteQR", {}).get("enabled") and contact.get("siteQR", {}).get("url"):
        contact["siteQR"]["qrImage"] = "assets/qrcodes/site-qr.png"

    # SEO paths
    seo = c.get("seo", {})
    if seo.get("ogImage"):
        seo["ogImage"] = to_asset(seo["ogImage"], "images")
    if seo.get("favicon"):
        seo["favicon"] = to_asset(seo["favicon"], "images")

    return c


def generate_site(config: dict, output_dir: str | Path) -> tuple[bool, list[str], list[str]]:
    """
    完整生成网站。
    返回 (成功, 错误列表, 警告列表)
    """
    output_dir = Path(output_dir)
    errors: list[str] = []
    warnings: list[str] = []

    # 1. 校验配置
    errors = validate_config(config)
    if errors:
        logger.error("配置校验失败: %d 个错误", len(errors))
        return False, errors, warnings

    # 2. 创建输出目录
    try:
        if output_dir.exists():
            # 清理旧输出
            for item in output_dir.iterdir():
                if item.is_file():
                    item.unlink()
                elif item.is_dir() and item.name != ".git":
                    shutil.rmtree(item)
        output_dir.mkdir(parents=True, exist_ok=True)
        logger.info("输出目录就绪: %s", output_dir)
    except Exception as e:
        return False, [f"无法创建输出目录: {e}"], warnings

    # 3. 处理资源
    try:
        asset_warnings = process_assets(config, output_dir)
        warnings.extend(asset_warnings)
        logger.info("资源处理完成, %d 个警告", len(asset_warnings))
    except Exception as e:
        logger.exception("资源处理失败")
        return False, [f"资源处理失败: {e}"], warnings

    # 4. 生成 config.js
    try:
        generate_config_js(config, output_dir)
        logger.info("config.js 生成成功")
    except Exception as e:
        logger.exception("config.js 生成失败")
        return False, [f"config.js 生成失败: {e}"], warnings

    # 5. 复制模板
    try:
        template_dir = get_template_dir()
        # 复制主站点模板
        template_html = template_dir / "index.html"
        if not template_html.exists():
            return False, [f"模板文件不存在: {template_html}"], warnings
        shutil.copy2(template_html, output_dir / "index.html")
        # 复制 CSS 目录
        css_src = template_dir / "css"
        if css_src.exists():
            css_dst = output_dir / "css"
            if css_dst.exists():
                shutil.rmtree(css_dst)
            shutil.copytree(css_src, css_dst)
        # 复制 JS 目录
        js_src = template_dir / "js"
        if js_src.exists():
            js_dst = output_dir / "js"
            if js_dst.exists():
                shutil.rmtree(js_dst)
            shutil.copytree(js_src, js_dst)
        # 复制管理后台模板
        admin_src = template_dir / "admin" / "index.html"
        if admin_src.exists():
            admin_dst = output_dir / "admin"
            admin_dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(admin_src, admin_dst / "index.html")
        logger.info("模板复制完成")
    except Exception as e:
        logger.exception("模板复制失败")
        return False, [f"模板复制失败: {e}"], warnings

    # 6. 可选：CNAME
    contact = config.get("contact", {})
    website = contact.get("website", {})
    if website.get("enabled") and website.get("url"):
        try:
            from urllib.parse import urlparse
            domain = urlparse(website["url"]).netloc
            if domain:
                (output_dir / "CNAME").write_text(domain + "\n", encoding="utf-8")
        except Exception:
            pass  # CNAME 不是必需的

    return True, [], warnings


# ============ CLI 入口辅助 ============

def load_config_json(path: str) -> dict:
    """从 JSON 文件加载配置"""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_default_config() -> dict:
    """获取默认示例配置"""
    return {
        "i18n": {
            "defaultLanguage": "en",
            "languages": ["en", "zh"]
        },
        "brand": {
            "name": {"en": "Your Brand", "zh": "您的品牌"},
            "slogan": {"en": "Everyday Elegance", "zh": "优雅每一天"},
            "logo": "",
            "primaryColor": "#C9A96E",
            "secondaryColor": "#2D2D2D",
            "bgColor": "#FFFFFF",
            "accentBg": "#FAF8F5"
        },
        "navigation": [
            {"id": "home", "label": {"en": "Home", "zh": "首页"}, "href": "#home"},
            {"id": "products", "label": {"en": "Products", "zh": "产品"}, "href": "#products"},
            {"id": "about", "label": {"en": "About", "zh": "关于"}, "href": "#about"},
            {"id": "contact", "label": {"en": "Contact", "zh": "联系"}, "href": "#contact"}
        ],
        "hero": {
            "image": "",
            "title": {"en": "Your Brand", "zh": "您的品牌"},
            "subtitle": {"en": "Everyday Elegance", "zh": "优雅每一天"},
            "ctaText": {"en": "Explore Collection", "zh": "探索产品"},
            "ctaLink": "#products"
        },
        "productsMeta": {
            "title": {"en": "Our Products", "zh": "我们的产品"}
        },
        "productCategories": [{"en": "All", "zh": "全部"}, {"en": "New Arrivals", "zh": "新品上市"}, {"en": "Best Sellers", "zh": "热销推荐"}, {"en": "Classic", "zh": "经典系列"}],
        "products": [
            {
                "name": {"en": "Freshwater Pearl Necklace", "zh": "淡水珍珠项链"},
                "category": {"en": "Best Sellers", "zh": "热销推荐"},
                "price": "$29.00",
                "image": "",
                "description": {"en": "Elegant freshwater pearls, perfect for daily wear.", "zh": "优雅淡水珍珠，适合日常佩戴"}
            }
        ],
        "about": {
            "image": "",
            "title": {"en": "About Us", "zh": "关于我们"},
            "paragraphs": [
                {"en": "Our brand was born from a passion for beauty.", "zh": "我们的品牌始于对美的追求。"},
                {"en": "Every piece is carefully selected to present the finest quality.", "zh": "每一件产品都经过精心挑选，只为呈现最好的品质。"}
            ]
        },
        "contact": {
            "title": {"en": "Contact Us", "zh": "联系我们"},
            "wechat": {
                "enabled": True,
                "qrImage": "",
                "label": {"en": "WeChat", "zh": "微信咨询"},
                "hint": {"en": "Scan to add on WeChat", "zh": "扫描二维码添加微信好友"},
                "modalTitle": {"en": "Add on WeChat", "zh": "添加微信"},
                "modalHint": {"en": "Scan the QR code with WeChat", "zh": "请使用微信扫描下方二维码"}
            },
            "whatsapp": {
                "enabled": True,
                "phone": "8613800138000",
                "message": {"en": "Hello, I'm interested in your products.", "zh": "你好，我对你们的产品很感兴趣"},
                "qrImage": "",
                "label": {"en": "WhatsApp", "zh": "WhatsApp 联系"},
                "hint": {"en": "Chat with us on WhatsApp", "zh": "点击通过 WhatsApp 联系我们"},
                "modalTitle": {"en": "WhatsApp", "zh": "WhatsApp 联系"},
                "modalHint": {"en": "Scan QR or click below to chat", "zh": "扫描二维码或点击下方按钮直接聊天"}
            },
            "website": {
                "enabled": False,
                "url": "",
                "label": {"en": "Visit Our Website", "zh": "访问官方网站"},
                "openNewTab": True
            },
            "email": {
                "enabled": False,
                "address": "",
                "label": {"en": "Send Email", "zh": "发送邮件"}
            },
            "siteQR": {
                "enabled": False,
                "url": "",
                "label": {"en": "Scan to Visit", "zh": "扫码访问网站"},
                "hint": {"en": "Scan QR code to open this site", "zh": "扫描二维码打开本网站"},
                "showOnPage": True
            }
        },
        "seo": {
            "title": {"en": "Your Brand | Elegant Jewelry", "zh": "您的品牌 | 优雅珠宝"},
            "description": {"en": "Discover handcrafted jewelry for everyday elegance.", "zh": "发现手工珠宝，点缀优雅日常。"},
            "keywords": "jewelry, accessories, fashion",
            "ogImage": "",
            "favicon": ""
        },
        "advanced": {
            "gaTrackingId": "",
            "showFloatingWhatsApp": True
        }
    }
