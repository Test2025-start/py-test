"""核心业务逻辑：配置校验、资源处理、网站生成"""

import json
import os
import re
import shutil
from pathlib import Path
from typing import Any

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
    """校验是否为有效图片"""
    if Image is None:
        return os.path.isfile(path)
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except Exception:
        return False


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
            return False
        if not validate_image(src_path):
            warnings.append(f"{label}: 不是有效的图片文件 - {src}")
            return False
        try:
            shutil.copy2(src_path, dest)
            return True
        except Exception as e:
            warnings.append(f"{label}: 复制失败 - {e}")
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

    # 产品图片
    products = config.get("products", [])
    for i, p in enumerate(products):
        if p.get("image"):
            ext = Path(p["image"]).suffix or ".jpg"
            safe_copy(p["image"], images_dir / f"product_{i+1}{ext}", f"产品图 #{i+1}")

    # 关于图片
    about = config.get("about", {})
    if about.get("image"):
        ext = Path(about["image"]).suffix or ".jpg"
        safe_copy(about["image"], images_dir / ("about" + ext), "关于图片")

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

    return warnings


def generate_whatsapp_qr(phone: str, message: str, output_path: Path) -> None:
    """生成 WhatsApp 二维码"""
    if qrcode is None:
        raise RuntimeError("请安装 qrcode 库: pip install qrcode[pil]")

    url = f"https://wa.me/{phone}"
    if message:
        url += f"?text={message}"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path))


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
            p["image"] = f"assets/images/product_{i+1}{orig.suffix}"

    about = c.get("about", {})
    if about.get("image"):
        about["image"] = to_asset(about["image"], "images")

    contact = c.get("contact", {})
    if contact.get("wechat", {}).get("qrImage"):
        contact["wechat"]["qrImage"] = "assets/qrcodes/wechat-qr.png"
    if contact.get("whatsapp", {}).get("enabled"):
        contact["whatsapp"]["qrImage"] = "assets/qrcodes/whatsapp-qr.png"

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
    except Exception as e:
        return False, [f"无法创建输出目录: {e}"], warnings

    # 3. 处理资源
    try:
        asset_warnings = process_assets(config, output_dir)
        warnings.extend(asset_warnings)
    except Exception as e:
        return False, [f"资源处理失败: {e}"], warnings

    # 4. 生成 config.js
    try:
        generate_config_js(config, output_dir)
    except Exception as e:
        return False, [f"config.js 生成失败: {e}"], warnings

    # 5. 复制模板
    try:
        template_dir = get_template_dir()
        template_html = template_dir / "index.html"
        if not template_html.exists():
            return False, [f"模板文件不存在: {template_html}"], warnings
        shutil.copy2(template_html, output_dir / "index.html")
    except Exception as e:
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
        "brand": {
            "name": "Your Brand",
            "slogan": "Everyday Elegance",
            "logo": "",
            "primaryColor": "#C9A96E",
            "secondaryColor": "#2D2D2D",
            "bgColor": "#FFFFFF",
            "accentBg": "#FAF8F5"
        },
        "navigation": [
            {"id": "home", "label": "首页", "href": "#home"},
            {"id": "products", "label": "产品", "href": "#products"},
            {"id": "about", "label": "关于", "href": "#about"},
            {"id": "contact", "label": "联系", "href": "#contact"}
        ],
        "hero": {
            "image": "",
            "title": "Your Brand",
            "subtitle": "Everyday Elegance",
            "ctaText": "探索产品",
            "ctaLink": "#products"
        },
        "productCategories": ["全部", "新品上市", "热销推荐", "经典系列"],
        "products": [
            {
                "name": "淡水珍珠项链",
                "category": "热销推荐",
                "price": "$29.00",
                "image": "",
                "description": "优雅淡水珍珠，适合日常佩戴"
            }
        ],
        "about": {
            "image": "",
            "title": "关于我们",
            "paragraphs": ["我们的品牌始于对美的追求。", "每一件产品都经过精心挑选，只为呈现最好的品质。"]
        },
        "contact": {
            "wechat": {
                "enabled": True,
                "qrImage": "",
                "label": "微信咨询",
                "hint": "扫描二维码添加微信好友",
                "modalTitle": "添加微信",
                "modalHint": "请使用微信扫描下方二维码"
            },
            "whatsapp": {
                "enabled": True,
                "phone": "8613800138000",
                "message": "你好，我对你们的产品很感兴趣",
                "qrImage": "",
                "label": "WhatsApp 联系",
                "hint": "点击通过 WhatsApp 联系我们",
                "modalTitle": "WhatsApp 联系",
                "modalHint": "扫描二维码或点击下方按钮直接聊天"
            },
            "website": {
                "enabled": False,
                "url": "",
                "label": "访问官方网站",
                "openNewTab": True
            },
            "email": {
                "enabled": False,
                "address": "",
                "label": "发送邮件"
            }
        },
        "seo": {
            "title": "Your Brand | Elegant Jewelry",
            "description": "Discover handcrafted jewelry for everyday elegance.",
            "keywords": "jewelry, accessories, fashion",
            "ogImage": "",
            "favicon": ""
        },
        "advanced": {
            "gaTrackingId": "",
            "showFloatingWhatsApp": True
        }
    }
