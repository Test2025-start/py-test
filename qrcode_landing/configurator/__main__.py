"""入口：CLI + GUI 双模式"""

import argparse
import json
import os
import sys
from pathlib import Path


# ============ 交互式 CLI ============

def _input_required(prompt: str, default: str = "") -> str:
    """要求用户输入非空值"""
    while True:
        val = input(f"  {prompt}").strip()
        if val:
            return val
        if default:
            return default
        print("  ⚠ 此项不能为空，请重新输入")


def _input_optional(prompt: str, default: str = "") -> str:
    """可选输入"""
    val = input(f"  {prompt}").strip()
    return val if val else default


def _input_yesno(prompt: str, default: bool = True) -> bool:
    """是/否输入"""
    hint = "[Y/n]" if default else "[y/N]"
    val = input(f"  {prompt} {hint}: ").strip().lower()
    if not val:
        return default
    return val in ("y", "yes", "是")


def _input_file(prompt: str, filetypes_desc: str = "图片") -> str:
    """输入文件路径，支持拖拽，自动去引号"""
    val = input(f"  {prompt}").strip().strip('"').strip("'")
    if val and os.path.isfile(val):
        return val
    if val:
        print(f"  ⚠ 文件不存在: {val}")
    return ""


def _input_color(prompt: str, default: str) -> str:
    """输入颜色值"""
    val = input(f"  {prompt} [{default}]: ").strip()
    if not val:
        return default
    if val and not val.startswith("#"):
        val = "#" + val
    return val if len(val) >= 4 else default


def run_interactive(core, output_default: str = "./output"):
    """交互式 CLI 主流程"""
    print()
    print("=" * 56)
    print("   QRCode 营销网站配置工具 — 交互式配置模式")
    print("=" * 56)
    print("  提示：直接回车使用默认值，图片路径可拖拽文件到终端")
    print()

    config = {}

    # ── 品牌信息 ──
    print("━" * 40)
    print("  📌 品牌信息")
    brand = {}
    brand["name"] = _input_required("品牌名称: ")
    brand["slogan"] = _input_optional("品牌标语: ", "Everyday Elegance")
    brand["logo"] = _input_file("Logo 图片路径（可选，直接回车跳过）: ")
    brand["primaryColor"] = _input_color("主色调（品牌强调色）", "#C9A96E")
    brand["secondaryColor"] = _input_color("辅助色（深色文字色）", "#2D2D2D")
    brand["bgColor"] = _input_color("背景色", "#FFFFFF")
    brand["accentBg"] = _input_color("区块底色", "#FAF8F5")
    config["brand"] = brand

    # ── 导航 ──
    print()
    lang = _input_optional("网站语言 (zh/en，默认 zh): ", "zh")
    if lang == "en":
        config["navigation"] = [
            {"id": "home", "label": "Home", "href": "#home"},
            {"id": "products", "label": "Products", "href": "#products"},
            {"id": "about", "label": "About", "href": "#about"},
            {"id": "contact", "label": "Contact", "href": "#contact"}
        ]
        all_label = "All"
        default_cats = "New Arrivals, Best Sellers, Classic"
    else:
        config["navigation"] = [
            {"id": "home", "label": "首页", "href": "#home"},
            {"id": "products", "label": "产品", "href": "#products"},
            {"id": "about", "label": "关于", "href": "#about"},
            {"id": "contact", "label": "联系", "href": "#contact"}
        ]
        all_label = "全部"
        default_cats = "新品上市, 热销推荐, 经典系列"

    # ── Hero ──
    print()
    print("━" * 40)
    print("  🎯 Hero 区域")
    hero = {}
    hero["image"] = _input_file("Hero 大图路径（可选）: ")
    hero["title"] = _input_optional("Hero 标题: ", brand["name"])
    hero["subtitle"] = _input_optional("Hero 副标题: ", brand["slogan"])
    hero["ctaText"] = _input_optional("CTA 按钮文字: ", "探索产品" if lang == "zh" else "Explore Collection")
    hero["ctaLink"] = _input_optional("CTA 按钮链接: ", "#products")
    config["hero"] = hero

    # ── 产品 ──
    print()
    print("━" * 40)
    print("  🛍️ 产品管理")
    cats_input = _input_optional(f"产品分类（逗号分隔）: ", default_cats)
    cats = [c.strip() for c in cats_input.split(",") if c.strip()]
    if all_label not in cats:
        cats.insert(0, all_label)
    config["productCategories"] = cats

    products = []
    print(f"  添加产品（至少添加 1 个，输入空名称结束）")
    idx = 1
    while True:
        print(f"\n  --- 产品 #{idx} ---")
        pname = input("  产品名称（留空结束）: ").strip()
        if not pname:
            if idx == 1:
                # 至少添加一个
                print("  ⚠ 至少需要一个产品，请继续添加")
                idx += 1
                continue
            break
        pcat = _input_optional(f"  分类 [{', '.join(cats[1:])}]: ", cats[1] if len(cats) > 1 else "")
        pprice = _input_optional("  价格: ", "")
        pimg = _input_file("  产品图片路径（可选）: ")
        pdesc = _input_optional("  描述: ", "")
        products.append({
            "name": pname,
            "category": pcat,
            "price": pprice,
            "image": pimg,
            "description": pdesc
        })
        idx += 1
    config["products"] = products

    # ── 品牌故事 ──
    print()
    print("━" * 40)
    print("  📖 品牌故事 / 关于我们")
    about = {}
    about["image"] = _input_file("关于图片路径（可选）: ")
    about["title"] = _input_optional("标题: ", "关于我们" if lang == "zh" else "About Us")
    print("  品牌故事内容（每行一个段落，输入空行结束）:")
    paragraphs = []
    while True:
        line = input("    > ").strip()
        if not line:
            break
        paragraphs.append(line)
    if not paragraphs:
        paragraphs = ["我们的品牌始于对美的追求。", "每一件产品都经过精心挑选，只为呈现最好的品质。"]
    about["paragraphs"] = paragraphs
    config["about"] = about

    # ── 联系方式 ──
    print()
    print("━" * 40)
    print("  📞 联系方式")
    contact = {}

    # 微信
    wx_enabled = _input_yesno("启用微信入口？", True)
    wechat = {"enabled": wx_enabled}
    if wx_enabled:
        wechat["qrImage"] = _input_file("微信二维码图片路径（可选）: ")
        wechat["label"] = _input_optional("按钮文字: ", "微信咨询")
        wechat["hint"] = _input_optional("提示文字: ", "扫描二维码添加微信好友")
        wechat["modalTitle"] = _input_optional("弹窗标题: ", "添加微信")
        wechat["modalHint"] = _input_optional("弹窗提示: ", "请使用微信扫描下方二维码")
    contact["wechat"] = wechat

    # WhatsApp
    wa_enabled = _input_yesno("启用 WhatsApp？", True)
    whatsapp = {"enabled": wa_enabled}
    if wa_enabled:
        whatsapp["phone"] = _input_required("WhatsApp 号码（含国家码，如 8613800138000）: ")
        whatsapp["message"] = _input_optional("招呼消息: ", "你好，我对你们的产品很感兴趣")
        whatsapp["qrImage"] = _input_file("WhatsApp 二维码图片（可选，留空自动生成）: ")
        whatsapp["label"] = _input_optional("按钮文字: ", "WhatsApp 联系")
        whatsapp["hint"] = _input_optional("提示文字: ", "点击通过 WhatsApp 联系我们")
        whatsapp["modalTitle"] = _input_optional("弹窗标题: ", "WhatsApp 联系")
        whatsapp["modalHint"] = _input_optional("弹窗提示: ", "扫描二维码或点击下方按钮直接聊天")
    contact["whatsapp"] = whatsapp

    # 网站
    ws_enabled = _input_yesno("启用个人网站入口？", False)
    website = {"enabled": ws_enabled}
    if ws_enabled:
        website["url"] = _input_required("网站 URL (https://...): ")
        website["label"] = _input_optional("按钮文字: ", "访问官方网站")
        website["openNewTab"] = True
    contact["website"] = website

    # 邮箱
    em_enabled = _input_yesno("启用邮箱入口？", False)
    email = {"enabled": em_enabled}
    if em_enabled:
        email["address"] = _input_required("邮箱地址: ")
        email["label"] = _input_optional("按钮文字: ", "发送邮件")
    contact["email"] = email

    config["contact"] = contact

    # ── SEO ──
    print()
    print("━" * 40)
    print("  🔍 SEO 设置")
    seo = {}
    seo["title"] = _input_optional("SEO 标题: ", f"{brand['name']} | Elegant Jewelry")
    seo["description"] = _input_optional("SEO 描述: ", f"Discover {brand['name']} - handcrafted jewelry for everyday elegance.")
    seo["keywords"] = _input_optional("SEO 关键词: ", "jewelry, accessories, fashion")
    seo["ogImage"] = _input_file("OG 分享图片（可选）: ")
    seo["favicon"] = _input_file("Favicon 图标（可选）: ")
    config["seo"] = seo

    # ── 高级 ──
    config["advanced"] = {
        "gaTrackingId": "",
        "showFloatingWhatsApp": True
    }

    # ── 输出目录 ──
    print()
    output_dir = _input_optional("输出目录: ", output_default)
    output_dir = os.path.abspath(output_dir)

    # ── 预览 & 确认 ──
    print()
    print("=" * 56)
    print("  📋 配置摘要")
    print("=" * 56)
    print(f"  品牌: {brand['name']}")
    print(f"  产品: {len(products)} 个")
    print(f"  分类: {', '.join(cats)}")
    print(f"  微信: {'✅ 启用' if wechat.get('enabled') else '❌ 未启用'}")
    print(f"  WhatsApp: {'✅ 启用' if whatsapp.get('enabled') else '❌ 未启用'}")
    print(f"  网站入口: {'✅ 启用' if website.get('enabled') else '❌ 未启用'}")
    print(f"  邮箱: {'✅ 启用' if email.get('enabled') else '❌ 未启用'}")
    print(f"  输出目录: {output_dir}")
    print()

    if not _input_yesno("确认生成？", True):
        print("已取消")
        return

    # ── 生成 ──
    print(f"\n正在生成网站到 {output_dir} ...")
    success, errors, warnings = core.generate_site(config, output_dir)

    if warnings:
        for w in warnings:
            print(f"  [WARN] {w}")

    if success:
        print(f"  [OK] 网站生成成功！")
        print(f"  📁 {output_dir}")
        print(f"  🌐 打开 {output_dir}/index.html 即可预览")
        # 询问是否保存配置
        if _input_yesno("是否保存当前配置为 JSON 文件？", True):
            cfg_path = os.path.join(output_dir, "config_saved.json")
            with open(cfg_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            print(f"  💾 配置已保存到: {cfg_path}")
            print(f"  下次可直接使用: python -m configurator --config {cfg_path}")
    else:
        for e in errors:
            print(f"  [ERROR] {e}")
        print("  ❌ 生成失败")


def main():
    parser = argparse.ArgumentParser(
        description="QRCode 营销网站配置工具 — 一键生成 Mejuri 风格营销网站"
    )
    parser.add_argument("--config", "-c", help="JSON 配置文件路径")
    parser.add_argument("--output", "-o", default="./output", help="输出目录（默认 ./output）")
    parser.add_argument("--interactive", "-i", action="store_true", help="交互式 CLI 模式")
    args = parser.parse_args()

    # CLI 模式
    if args.config:
        from . import core
        try:
            cfg = core.load_config_json(args.config)
        except Exception as e:
            print(f"[ERROR] 无法加载配置文件: {e}")
            sys.exit(1)

        print(f"正在生成网站到 {args.output} ...")
        success, errors, warnings = core.generate_site(cfg, args.output)

        if warnings:
            for w in warnings:
                print(f"[WARN] {w}")

        if success:
            print(f"[OK] 网站生成成功: {args.output}")
            sys.exit(0)
        else:
            for e in errors:
                print(f"[ERROR] {e}")
            sys.exit(1)

    # 交互式 CLI
    if args.interactive:
        from . import core
        run_interactive(core, args.output)
        return

    # 默认：显示帮助（GUI 已废弃，请使用 Web 管理后台）
    print("=" * 56)
    print("  QRCode 营销网站配置工具")
    print("=" * 56)
    print()
    print("  GUI 桌面工具已废弃，推荐使用 Web 管理后台：")
    print("    cd qrcode_landing/admin")
    print("    python app.py")
    print()
    print("  CLI 模式可用：")
    print("    python -m configurator --config config.json --output ./output")
    print("    python -m configurator --interactive")
    print()
    parser.print_help()


if __name__ == "__main__":
    main()
