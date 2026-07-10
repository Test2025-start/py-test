"""DEV → PROD 配置同步脚本

将 DEV 环境的正确配置同步到 PROD 线上环境：
1. 读取 current_config_dev.json
2. 将本地图片路径转为 base64 内联
3. 修正 siteQR 等 URL 指向 PROD
4. 生成 config.live.js 并部署到 PROD 仓库
"""
import json
import base64
import re
from pathlib import Path
from datetime import datetime

# === 路径配置（从环境注册表读取，不硬编码）===
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from shared.env_registry import get_env

PROJECT_ROOT = Path(__file__).parent.parent          # qrcode_landing/
PYTEST_ROOT = PROJECT_ROOT.parent                     # py-test/
_DEV_ENV = get_env("dev")
_PROD_ENV = get_env("prod")
DEV_CONFIG_PATH = PROJECT_ROOT / "admin" / "_data" / _DEV_ENV["config_file"]
PROD_OUTPUT_DIR = PYTEST_ROOT / _PROD_ENV["output_dir"]
ASSETS_DIR = PROJECT_ROOT / "assets" / "dev_images"

# PROD 部署信息（从注册表）
PROD_REPO = _PROD_ENV["repo_url"]
PROD_BRANCH = _PROD_ENV["branch"]
PROD_SITE_URL = _PROD_ENV.get("site_url", "")


def load_dev_config() -> dict:
    """加载 DEV 配置"""
    with open(DEV_CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def image_file_to_base64(file_path: str) -> str:
    """
    将图片文件转换为 base64 data URI
    
    支持两种格式：
    1. 本地绝对路径 (D:\\xxx\\yyy.png)
    2. 相对于 assets/dev_images 的文件名 (product_01_xxx.svg)
    """
    if not file_path or not file_path.strip():
        return ""
    
    # 尝试解析为实际文件路径
    # 处理 Windows 路径中的转义
    clean_path = file_path.replace("\\\\", "\\").replace("\\", "/")
    
    # 如果是绝对路径，直接使用
    if clean_path.startswith("/") or (len(clean_path) > 1 and clean_path[1] == ":"):
        p = Path(clean_path)
    else:
        # 相对路径，在 assets 目录查找
        p = ASSETS_DIR / Path(clean_path).name
    
    if not p.exists():
        print(f"  [WARN] Image not found: {file_path}")
        return ""
    
    # 读取并编码
    ext = p.suffix.lower()
    mime_types = {
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    mime = mime_types.get(ext, "application/octet-stream")
    
    with open(p, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    
    return f"data:{mime};base64,{b64}"


def process_images_in_config(config: dict) -> dict:
    """
    递归处理配置中所有图片字段，将本地路径转为 base64
    
    图片字段特征：
    - key 包含: image, logo, qrImage, ogImage, favicon
    - value 是本地绝对路径 (D:\\xxx 或 /xxx)
    """
    IMAGE_KEYS = {"image", "logo", "qrImage", "ogImage", "favicon", 
                  "hero_img", "wx_qr", "wa_qr", "sq_qr", "seo_og",
                  "brand_logo", "about_img", "hero_img", "new_pimg"}
    
    def process_value(key: str, value):
        if isinstance(value, str):
            # 检查是否为本地文件路径（Windows 绝对路径或相对图片路径）
            is_image_key = any(ik in key.lower() for ik in ["image", "logo", "qr", "favicon"])
            if is_image_key and (
                value.startswith(("D:", "C:", "/", "\\")) or 
                re.match(r'^[a-zA-Z]:', value) or
                "/" in value.replace("\\", "/").split("/")[-1]
            ):
                if value and not value.startswith("http") and not value.startswith("data:"):
                    result = image_file_to_base64(value)
                    if result:
                        print(f"  [OK] {key}: converted ({len(result)} chars)")
                        return result
            return value
        elif isinstance(value, dict):
            return {k: process_value(k, v) for k, v in value.items()}
        elif isinstance(value, list):
            return [process_value(str(i), item) if isinstance(item, dict) else item for i, item in enumerate(value)]
        return value
    
    return {k: process_value(k, v) for k, v in config.items()}


def fix_urls_for_prod(config: dict) -> dict:
    """修正 DEV 特定的 URL 为 PROD 地址"""
    # 修正 siteQR URL
    if config.get("contact", {}).get("siteQR", {}).get("url", ""):
        dev_url = "https://test2025-start.github.io/dev-tyla-rita-brand-site/"
        if dev_url in config["contact"]["siteQR"]["url"]:
            config["contact"]["siteQR"]["url"] = PROD_SITE_URL
            print(f"  [OK] siteQR URL -> PROD")
    
    return config


def generate_live_js(config: dict) -> str:
    """生成 config.live.js 内容"""
    version = datetime.now().strftime("v%Y%m%d%H%M%S")
    js_content = json.dumps(config, ensure_ascii=False, indent=2)
    return f"/* {version} */\nwindow.SITE_CONFIG = {js_content};"


def main():
    import sys
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    
    print("=" * 60)
    print("[SYNC] DEV -> PROD Config Sync Tool")
    print("=" * 60)

    # 0. 文档 drift 检测（过期则中止部署）
    import subprocess
    r = subprocess.run([sys.executable, str(Path(__file__).parent / "sync_docs.py"), "--check"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print("❌ 文档漂移，请先运行 `python scripts/sync_docs.py` 修正；已中止部署。")
        return
    
    # 1. 加载 DEV 配置
    print("\n[1/5] Loading DEV config...")
    dev_config = load_dev_config()
    print(f"   品牌: {dev_config.get('brand', {}).get('name', {})}")
    print(f"   产品数: {len(dev_config.get('products', []))}")
    print(f"   分类数: {len(dev_config.get('productCategories', []))}")
    
    # 2. 处理图片 → base64
    print("\n[2/5] Converting images to base64...")
    config_with_images = process_images_in_config(dev_config.copy())
    
    # 3. 修正 URL
    print("\n[3/5] Fixing URLs for PROD...")
    prod_config = fix_urls_for_prod(config_with_images)
    
    # 4. 生成 config.live.js
    print("\n[4/5] Generating config.live.js...")
    live_js = generate_live_js(prod_config)
    
    # 确保输出目录存在
    PROD_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    output_path = PROD_OUTPUT_DIR / "config.live.js"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(live_js)
    
    file_size = output_path.stat().st_size
    print(f"   [OK] Saved: {output_path}")
    print(f"   [INFO] File size: {file_size:,} bytes ({file_size//1024} KB)")
    
    # 5. 输出摘要
    print("\n" + "=" * 60)
    print("[SUMMARY] Sync Summary")
    print("=" * 60)
    brand = prod_config.get("brand", {})
    print(f"   品牌名:     {brand.get('name', {})}")
    print(f"   产品分类:   {[c.get('zh','') for c in prod_config.get('productCategories', [])]}")
    print(f"   产品数量:   {len(prod_config.get('products', []))}")
    contact = prod_config.get("contact", {})
    print(f"   WhatsApp:  {'[ON]' if contact.get('whatsapp',{}).get('enabled') else '[OFF]'} {contact.get('whatsapp',{}).get('phone','')}")
    print(f"   WeChat:     {'[ON]' if contact.get('wechat',{}).get('enabled') else '[OFF]'}")
    print(f"   Email:      {'[ON]' if contact.get('email',{}).get('enabled') else '[OFF]'} {contact.get('email',{}).get('address','')}")
    print(f"   Site QR:    {'[ON]' if contact.get('siteQR',{}).get('enabled') else '[OFF]'}")
    
    print("\n[DONE] Sync complete! config.live.js 已生成到本地")
    print(f"   目标仓库: {PROD_REPO}")
    print(f"   目标分支: {PROD_BRANCH}")
    print(f"   访问地址: {PROD_SITE_URL}")

    # 6. 部署到 PROD（交互确认，非强推，经 shared.deploy 护栏入口）
    print("\n" + "=" * 60)
    print("[DEPLOY] 部署到 PROD（经护栏入口）")
    print("=" * 60)
    ans = input("\n⚠️  确认部署到 PROD？输入 yes 继续，其他取消: ").strip().lower()
    if ans != "yes":
        print("已取消部署（config.live.js 已生成到本地，未推送）")
        return
    from shared.deploy import deploy
    ok, msg = deploy("prod", confirm=True, output_dir=str(PROD_OUTPUT_DIR))
    print(("✅ " if ok else "❌ ") + msg)


if __name__ == "__main__":
    main()
