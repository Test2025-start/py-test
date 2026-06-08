"""Tkinter GUI 界面 — QRCode 营销网站配置工具"""

import json
import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

# 兼容直接运行和包内导入
try:
    from . import core
except ImportError:
    import core


class ConfiguratorApp:
    """配置工具主窗口"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("QRCode 营销网站配置工具")
        self.root.geometry("760x620")
        self.root.minsize(700, 550)
        self.root.configure(bg="#f5f5f5")

        self.config = core.get_default_config()
        self.product_rows: list[dict] = []  # 产品列表行的 widget 引用
        self.output_dir = tk.StringVar(value=str(Path.home() / "Desktop" / "my-website"))
        self.status_text = tk.StringVar(value="等待操作...")

        self._build_ui()
        self._load_to_ui()

    # ============ UI 构建 ============

    def _build_ui(self):
        # Notebook (标签页)
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8, 0))

        self.tab_brand = ttk.Frame(notebook)
        self.tab_products = ttk.Frame(notebook)
        self.tab_pages = ttk.Frame(notebook)
        self.tab_contact = ttk.Frame(notebook)
        self.tab_output = ttk.Frame(notebook)

        notebook.add(self.tab_brand, text="  品牌  ")
        notebook.add(self.tab_products, text="  产品  ")
        notebook.add(self.tab_pages, text="  页面内容  ")
        notebook.add(self.tab_contact, text="  联系  ")
        notebook.add(self.tab_output, text="  输出  ")

        self._build_brand_tab()
        self._build_products_tab()
        self._build_pages_tab()
        self._build_contact_tab()
        self._build_output_tab()

        # 底部状态栏 + 生成按钮
        bottom = ttk.Frame(self.root)
        bottom.pack(fill=tk.X, padx=8, pady=8)

        gen_btn = ttk.Button(bottom, text="⚡ 一键生成营销网站", command=self._on_generate)
        gen_btn.pack(side=tk.RIGHT, padx=4)

        status_label = ttk.Label(bottom, textvariable=self.status_text, foreground="#888")
        status_label.pack(side=tk.LEFT)

    def _build_brand_tab(self):
        f = self.tab_brand
        f.columnconfigure(1, weight=1)

        row = self._add_field(f, "品牌名称", "brand.name", 0)
        self._add_field(f, "品牌标语", "brand.slogan", 1)
        self._add_file_field(f, "Logo 图片", "brand.logo", 2, [("图片", "*.png *.jpg *.jpeg *.webp")])
        self._add_field(f, "主色调", "brand.primaryColor", 3)
        self._add_field(f, "辅助色", "brand.secondaryColor", 4)
        self._add_field(f, "背景色", "brand.bgColor", 5)
        self._add_field(f, "区块底色", "brand.accentBg", 6)

    def _build_products_tab(self):
        f = self.tab_products
        f.columnconfigure(0, weight=1)

        # 分类管理
        cat_frame = ttk.LabelFrame(f, text="产品分类（逗号分隔）")
        cat_frame.pack(fill=tk.X, padx=8, pady=4)
        self.categories_var = tk.StringVar()
        ttk.Entry(cat_frame, textvariable=self.categories_var).pack(fill=tk.X, padx=8, pady=4)

        # 产品列表容器
        list_frame = ttk.LabelFrame(f, text="产品列表")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        # 使用 Canvas + Scrollbar
        canvas = tk.Canvas(list_frame, bg="#fff", highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=canvas.yview)
        self.product_inner = ttk.Frame(canvas)

        self.product_inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.product_inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 鼠标滚轮支持
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # 添加按钮
        btn_frame = ttk.Frame(f)
        btn_frame.pack(fill=tk.X, padx=8, pady=4)
        ttk.Button(btn_frame, text="＋ 添加产品", command=self._add_product_row).pack(side=tk.LEFT)

    def _build_pages_tab(self):
        f = self.tab_pages
        f.columnconfigure(1, weight=1)

        # Hero
        hero_frame = ttk.LabelFrame(f, text="Hero 区域")
        hero_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=4)

        self._add_file_field(hero_frame, "Hero 大图", "hero.image", 0, [("图片", "*.jpg *.jpeg *.png *.webp")])
        self._add_field(hero_frame, "标题", "hero.title", 1)
        self._add_field(hero_frame, "副标题", "hero.subtitle", 2)
        self._add_field(hero_frame, "按钮文字", "hero.ctaText", 3)
        self._add_field(hero_frame, "按钮链接", "hero.ctaLink", 4)

        # About
        about_frame = ttk.LabelFrame(f, text="品牌故事 / 关于我们")
        about_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8, pady=4)

        self._add_file_field(about_frame, "关于图片", "about.image", 0, [("图片", "*.jpg *.jpeg *.png *.webp")])
        self._add_field(about_frame, "标题", "about.title", 1)

        ttk.Label(about_frame, text="内容（每行一个段落）").grid(row=2, column=0, sticky="nw", padx=4, pady=2)
        self.about_text = tk.Text(about_frame, height=4, width=50)
        self.about_text.grid(row=2, column=1, sticky="ew", padx=4, pady=2)

    def _build_contact_tab(self):
        f = self.tab_contact
        f.columnconfigure(1, weight=1)

        # 微信
        wx_frame = ttk.LabelFrame(f, text="微信设置")
        wx_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=4)
        self._add_checkbox(wx_frame, "启用微信入口", "contact.wechat.enabled", 0)
        self._add_file_field(wx_frame, "QR 图片", "contact.wechat.qrImage", 1, [("图片", "*.png *.jpg *.jpeg")])
        self._add_field(wx_frame, "按钮文字", "contact.wechat.label", 2)
        self._add_field(wx_frame, "提示文字", "contact.wechat.hint", 3)

        # WhatsApp
        wa_frame = ttk.LabelFrame(f, text="WhatsApp 设置")
        wa_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8, pady=4)
        self._add_checkbox(wa_frame, "启用 WhatsApp", "contact.whatsapp.enabled", 0)
        self._add_field(wa_frame, "手机号码", "contact.whatsapp.phone", 1)
        self._add_field(wa_frame, "招呼消息", "contact.whatsapp.message", 2)
        self._add_file_field(wa_frame, "QR 图片（可选）", "contact.whatsapp.qrImage", 3, [("图片", "*.png *.jpg *.jpeg")])
        self._add_field(wa_frame, "按钮文字", "contact.whatsapp.label", 4)

        # 个人网站
        ws_frame = ttk.LabelFrame(f, text="个人网站")
        ws_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=4)
        self._add_checkbox(ws_frame, "显示网站入口", "contact.website.enabled", 0)
        self._add_field(ws_frame, "网站 URL", "contact.website.url", 1)
        self._add_field(ws_frame, "按钮文字", "contact.website.label", 2)
        self._add_checkbox(ws_frame, "新窗口打开", "contact.website.openNewTab", 3)

        # 邮箱
        em_frame = ttk.LabelFrame(f, text="邮箱（可选）")
        em_frame.grid(row=3, column=0, columnspan=2, sticky="ew", padx=8, pady=4)
        self._add_checkbox(em_frame, "显示邮箱", "contact.email.enabled", 0)
        self._add_field(em_frame, "邮箱地址", "contact.email.address", 1)

    def _build_output_tab(self):
        f = self.tab_output
        f.columnconfigure(1, weight=1)

        self._add_field(f, "SEO 标题", "seo.title", 0)
        self._add_field(f, "SEO 描述", "seo.description", 1)
        self._add_field(f, "SEO 关键词", "seo.keywords", 2)
        self._add_file_field(f, "Open Graph 图片", "seo.ogImage", 3, [("图片", "*.png *.jpg *.jpeg")])

        ttk.Label(f, text="输出目录").grid(row=4, column=0, sticky="w", padx=4, pady=4)
        ttk.Entry(f, textvariable=self.output_dir).grid(row=4, column=1, sticky="ew", padx=4, pady=4)
        ttk.Button(f, text="浏览...", command=self._browse_output).grid(row=4, column=2, padx=4)

    # ============ 辅助方法 ============

    def _set_nested(self, path: str, value):
        """通过点分隔路径设置嵌套字典值"""
        keys = path.split(".")
        d = self.config
        for k in keys[:-1]:
            if k not in d:
                d[k] = {}
            d = d[k]
        d[keys[-1]] = value

    def _get_nested(self, path: str):
        """通过点分隔路径获取嵌套字典值"""
        keys = path.split(".")
        d = self.config
        for k in keys:
            d = d.get(k, {})
        return d if isinstance(d, (str, bool, int, float, list)) else ""

    def _add_field(self, parent, label: str, config_path: str, row: int):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=4, pady=2)
        var = tk.StringVar(value=str(self._get_nested(config_path) or ""))
        entry = ttk.Entry(parent, textvariable=var)
        entry.grid(row=row, column=1, sticky="ew", padx=4, pady=2)
        entry.config_path = config_path
        entry.var = var

    def _add_file_field(self, parent, label: str, config_path: str, row: int, filetypes: list):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=4, pady=2)
        var = tk.StringVar(value=str(self._get_nested(config_path) or ""))
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=1, sticky="ew", padx=4, pady=2)
        entry = ttk.Entry(frame, textvariable=var)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entry.config_path = config_path
        entry.var = var
        btn = ttk.Button(frame, text="浏览...",
                         command=lambda v=var, ft=filetypes: self._browse_file(v, ft))
        btn.pack(side=tk.RIGHT, padx=(4, 0))

    def _add_checkbox(self, parent, label: str, config_path: str, row: int):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=4, pady=2)
        var = tk.BooleanVar(value=bool(self._get_nested(config_path)))
        cb = ttk.Checkbutton(parent, variable=var)
        cb.grid(row=row, column=1, sticky="w", padx=4, pady=2)
        cb.config_path = config_path
        cb.var = var

    def _browse_file(self, var: tk.StringVar, filetypes: list):
        path = filedialog.askopenfilename(filetypes=filetypes)
        if path:
            var.set(path)

    def _browse_output(self):
        path = filedialog.askdirectory()
        if path:
            self.output_dir.set(path)

    # ============ 产品管理 ============

    def _add_product_row(self, data: dict = None):
        if data is None:
            data = {"name": "", "category": "", "price": "", "image": "", "description": ""}
        idx = len(self.config["products"]) + 1
        row_frame = ttk.Frame(self.product_inner)
        row_frame.pack(fill=tk.X, padx=4, pady=2)

        ttk.Label(row_frame, text=f"#{idx}", width=3).pack(side=tk.LEFT)
        name_var = tk.StringVar(value=data.get("name", ""))
        ttk.Entry(row_frame, textvariable=name_var, width=14).pack(side=tk.LEFT, padx=2)
        cat_var = tk.StringVar(value=data.get("category", ""))
        ttk.Entry(row_frame, textvariable=cat_var, width=10).pack(side=tk.LEFT, padx=2)
        price_var = tk.StringVar(value=data.get("price", ""))
        ttk.Entry(row_frame, textvariable=price_var, width=8).pack(side=tk.LEFT, padx=2)

        img_var = tk.StringVar(value=data.get("image", ""))
        ttk.Entry(row_frame, textvariable=img_var, width=20).pack(side=tk.LEFT, padx=2)
        ttk.Button(row_frame, text="图", width=2,
                   command=lambda v=img_var: self._browse_file(v, [("图片", "*.jpg *.png *.webp")])
                   ).pack(side=tk.LEFT)

        ttk.Button(row_frame, text="✕", width=2,
                   command=lambda f=row_frame, d=data: self._remove_product(f, d)
                   ).pack(side=tk.RIGHT, padx=2)

        self.product_rows.append({
            "frame": row_frame, "name": name_var, "category": cat_var,
            "price": price_var, "image": img_var, "orig_data": data
        })
        self.config["products"].append(data)

    def _remove_product(self, frame: tk.Widget, data: dict):
        frame.destroy()
        if data in self.config["products"]:
            self.config["products"].remove(data)
        self.product_rows = [r for r in self.product_rows if r["frame"].winfo_exists()]
        self._refresh_product_numbers()

    def _refresh_product_numbers(self):
        for i, row in enumerate(self.product_rows, 1):
            for child in row["frame"].winfo_children():
                if isinstance(child, ttk.Label):
                    child.config(text=f"#{i}")
                    break

    # ============ UI ↔ Config 数据同步 ============

    def _load_to_ui(self):
        """加载配置到 UI"""
        # 产品分类
        self.categories_var.set(", ".join(self.config.get("productCategories", [])))

        # 产品列表
        for p in self.config.get("products", []):
            self._add_product_row(p.copy())

        # 品牌故事文本
        about = self.config.get("about", {})
        text = "\n".join(about.get("paragraphs", []))
        self.about_text.delete("1.0", tk.END)
        self.about_text.insert("1.0", text)

    def _collect_from_ui(self):
        """从 UI 收集配置数据"""
        # 遍历所有输入控件
        def collect_widget(w: tk.Widget):
            if not isinstance(w, tk.Widget):
                return
            if hasattr(w, 'config_path') and hasattr(w, 'var'):
                val = w.var.get()
                if isinstance(w.var, tk.BooleanVar):
                    val = bool(val)
                elif isinstance(w.var, tk.StringVar):
                    val = str(val)
                self._set_nested(w.config_path, val)
            for child in w.winfo_children():
                collect_widget(child)

        collect_widget(self.tab_brand)
        collect_widget(self.tab_pages)
        collect_widget(self.tab_contact)
        collect_widget(self.tab_output)

        # 产品数据
        products = []
        for row in self.product_rows:
            if not row["frame"].winfo_exists():
                continue
            products.append({
                "name": row["name"].get(),
                "category": row["category"].get(),
                "price": row["price"].get(),
            })
            # 保留原图片路径
            if row["orig_data"].get("image"):
                products[-1]["image"] = row["image"].get() or row["orig_data"]["image"]
            else:
                products[-1]["image"] = row["image"].get()
            if row["orig_data"].get("description"):
                products[-1]["description"] = row["orig_data"]["description"]
        self.config["products"] = products

        # 分类
        cats = [c.strip() for c in self.categories_var.get().split(",") if c.strip()]
        if "全部" not in cats:
            cats.insert(0, "全部")
        self.config["productCategories"] = cats

        # 品牌故事
        about_text = self.about_text.get("1.0", tk.END).strip()
        paragraphs = [p.strip() for p in about_text.split("\n") if p.strip()]
        if "about" not in self.config:
            self.config["about"] = {}
        self.config["about"]["paragraphs"] = paragraphs

    # ============ 生成 ============

    def _on_generate(self):
        self.status_text.set("正在收集配置...")
        self.root.update_idletasks()

        self._collect_from_ui()

        # 保存配置到输出目录
        output_dir = Path(self.output_dir.get())

        def _run():
            success, errors, warnings = core.generate_site(self.config, output_dir)

            def _done():
                if success:
                    msg = "网站生成成功！\n\n"
                    msg += f"输出目录：{output_dir}\n"
                    if warnings:
                        msg += f"\n⚠ 警告 ({len(warnings)}):\n" + "\n".join(f"  - {w}" for w in warnings[:10])
                    self.status_text.set(f"✅ 生成成功 → {output_dir}")
                    if messagebox.askyesno("生成成功", msg + "\n\n是否打开输出目录？"):
                        os.startfile(str(output_dir))
                else:
                    msg = "生成失败！\n\n" + "\n".join(f"  ✕ {e}" for e in errors)
                    self.status_text.set("❌ 生成失败")
                    messagebox.showerror("生成失败", msg)

            self.root.after(0, _done)

        threading.Thread(target=_run, daemon=True).start()


def main():
    root = tk.Tk()
    app = ConfiguratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
