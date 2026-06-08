"""Tkinter GUI 界面 — QRCode 营销网站配置工具"""

import json
import os
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

# 兼容直接运行和包内导入
try:
    from . import core
except ImportError:
    import core


# ============ 部署设置持久化 ============

def _deploy_config_path() -> Path:
    """部署配置文件路径"""
    return Path(__file__).parent / ".deploy_config.json"


def load_deploy_config() -> dict:
    """加载部署设置"""
    p = _deploy_config_path()
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"repo_url": "", "branch": "gh-pages", "token": ""}


def save_deploy_config(cfg: dict):
    """保存部署设置"""
    _deploy_config_path().write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


# ============ Git 部署逻辑 ============

def deploy_to_github(output_dir: str, repo_url: str, branch: str, token: str) -> tuple[bool, str]:
    """
    将 output_dir 中的内容推送到 GitHub 仓库指定分支。
    返回 (成功, 消息)
    """
    output = Path(output_dir)
    if not output.exists():
        return False, f"输出目录不存在: {output_dir}"

    # 检查 git 是否可用
    try:
        subprocess.run(["git", "--version"], capture_output=True, check=True)
    except Exception:
        return False, "未找到 Git，请先安装 Git"

    # 拼接带 token 的远程 URL
    if token and repo_url.startswith("https://"):
        remote_url = repo_url.replace("https://", f"https://{token}@")
    elif token and repo_url.startswith("http://"):
        remote_url = repo_url.replace("http://", f"http://{token}@")
    else:
        remote_url = repo_url

    cwd = str(output)

    def _git(args: list) -> tuple[int, str, str]:
        """在 output 目录执行 git 命令"""
        r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
        return r.returncode, r.stdout.strip(), r.stderr.strip()

    # 1. 初始化 git（如果还没有）
    git_dir = output / ".git"
    if not git_dir.exists():
        code, out, err = _git(["init"])
        if code != 0:
            return False, f"git init 失败: {err}"

    # 2. 确保目标分支存在
    code, out, err = _git(["rev-parse", "--verify", branch])
    branch_exists = (code == 0)

    # 3. 设置远程仓库
    _git(["remote", "remove", "origin"])
    code, out, err = _git(["remote", "add", "origin", remote_url])
    if code != 0:
        return False, f"添加远程仓库失败: {err}"

    # 4. 添加所有文件
    _git(["add", "-A"])

    # 5. 提交（允许空提交）
    code, out, err = _git(["commit", "-m", f"Deploy: site update", "--allow-empty"])
    # commit 可能因为无变化而失败，这是正常的

    # 6. 强制推送到目标分支
    if branch_exists:
        push_args = ["push", "-f", "origin", f"HEAD:{branch}"]
    else:
        push_args = ["push", "-f", "origin", f"HEAD:{branch}"]

    code, out, err = _git(push_args)
    if code != 0:
        # 提供更友好的错误提示
        if "Authentication failed" in err or "403" in err:
            return False, "认证失败，请检查 GitHub Token 是否正确"
        if "remote not found" in err.lower() or "Repository not found" in err:
            return False, f"仓库不存在或无权访问: {repo_url}"
        return False, f"推送失败: {err}"

    return True, f"部署成功！推送到 {branch} 分支"


def get_github_pages_url(repo_url: str) -> str:
    """根据仓库 URL 推导 GitHub Pages 地址"""
    # https://github.com/user/repo.git → https://user.github.io/repo
    import re
    m = re.match(r'https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?$', repo_url)
    if m:
        user = m.group(1)
        repo = m.group(2)
        return f"https://{user}.github.io/{repo}/"
    return ""


class ConfiguratorApp:
    """配置工具主窗口"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("QRCode 营销网站配置工具 — 一键生成 & 部署")
        self.root.geometry("780x680")
        self.root.minsize(700, 580)
        self.root.configure(bg="#f5f5f5")

        self.config = core.get_default_config()
        self.product_rows: list[dict] = []  # 产品列表行的 widget 引用
        self.output_dir = tk.StringVar(value=str(Path.home() / "Desktop" / "my-website"))
        self.status_text = tk.StringVar(value="等待操作...")

        # 部署配置
        self.deploy_cfg = load_deploy_config()
        self.deploy_repo = tk.StringVar(value=self.deploy_cfg.get("repo_url", ""))
        self.deploy_branch = tk.StringVar(value=self.deploy_cfg.get("branch", "gh-pages"))
        self.deploy_token = tk.StringVar(value=self.deploy_cfg.get("token", ""))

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

        self.deploy_btn = ttk.Button(bottom, text="🚀 一键生成并发布", command=self._on_generate_and_deploy)
        self.deploy_btn.pack(side=tk.RIGHT, padx=4)

        gen_btn = ttk.Button(bottom, text="📁 仅生成网站", command=self._on_generate)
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

        # 网站入口二维码
        siteqr_frame = ttk.LabelFrame(f, text="网站入口二维码（扫码进入网站）")
        siteqr_frame.grid(row=4, column=0, columnspan=2, sticky="ew", padx=8, pady=4)
        self._add_checkbox(siteqr_frame, "启用入口二维码", "contact.siteQR.enabled", 0)
        self._add_field(siteqr_frame, "网站 URL（部署后地址）", "contact.siteQR.url", 1)
        self._add_field(siteqr_frame, "二维码标签", "contact.siteQR.label", 2)
        self._add_field(siteqr_frame, "提示文字", "contact.siteQR.hint", 3)
        self._add_checkbox(siteqr_frame, "网页中展示入口二维码", "contact.siteQR.showOnPage", 4)
        self._add_file_field(siteqr_frame, "自定义二维码图片（可选）", "contact.siteQR.qrImage", 5, [("图片", "*.png *.jpg *.jpeg")])

    def _build_output_tab(self):
        f = self.tab_output
        f.columnconfigure(1, weight=1)

        # 多语言设置
        i18n_frame = ttk.LabelFrame(f, text="多语言设置 (Multi-language)")
        i18n_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=4)

        ttk.Label(i18n_frame, text="默认语言").grid(row=0, column=0, sticky="w", padx=4, pady=2)
        self.i18n_default = tk.StringVar(value="en")
        i18n_combo = ttk.Combobox(i18n_frame, textvariable=self.i18n_default, values=["en", "zh"], state="readonly", width=10)
        i18n_combo.grid(row=0, column=1, sticky="w", padx=4, pady=2)

        ttk.Label(i18n_frame, text="启用的语言（逗号分隔，如 en, zh）").grid(row=1, column=0, sticky="w", padx=4, pady=2)
        self.i18n_langs_var = tk.StringVar(value="en, zh")
        ttk.Entry(i18n_frame, textvariable=self.i18n_langs_var, width=30).grid(row=1, column=1, sticky="ew", padx=4, pady=2)

        ttk.Label(i18n_frame, text="扩展语言: 在 template/index.html 的 I18N 对象中添加新语言即可", foreground="#888", font=("", 8)).grid(row=2, column=1, sticky="w", padx=4, pady=(0, 4))

        # SEO
        seo_frame = ttk.LabelFrame(f, text="SEO 设置")
        seo_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8, pady=4)

        self._add_field(seo_frame, "SEO 标题", "seo.title", 0)
        self._add_field(seo_frame, "SEO 描述", "seo.description", 1)
        self._add_field(seo_frame, "SEO 关键词", "seo.keywords", 2)
        self._add_file_field(seo_frame, "Open Graph 图片", "seo.ogImage", 3, [("图片", "*.png *.jpg *.jpeg")])

        # 输出目录
        out_frame = ttk.LabelFrame(f, text="本地输出目录")
        out_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=4)

        ttk.Label(out_frame, text="输出目录").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        ttk.Entry(out_frame, textvariable=self.output_dir).grid(row=0, column=1, sticky="ew", padx=4, pady=4)
        ttk.Button(out_frame, text="浏览...", command=self._browse_output).grid(row=0, column=2, padx=4)

        # GitHub 部署配置
        deploy_frame = ttk.LabelFrame(f, text="GitHub Pages 一键部署（可选，用于网站生效）")
        deploy_frame.grid(row=3, column=0, columnspan=2, sticky="ew", padx=8, pady=4)

        ttk.Label(deploy_frame, text="仓库 URL").grid(row=0, column=0, sticky="w", padx=4, pady=2)
        ttk.Entry(deploy_frame, textvariable=self.deploy_repo, width=50).grid(row=0, column=1, sticky="ew", padx=4, pady=2)

        ttk.Label(deploy_frame, text="分支名称").grid(row=1, column=0, sticky="w", padx=4, pady=2)
        ttk.Entry(deploy_frame, textvariable=self.deploy_branch, width=20).grid(row=1, column=1, sticky="w", padx=4, pady=2)

        ttk.Label(deploy_frame, text="GitHub Token").grid(row=2, column=0, sticky="w", padx=4, pady=2)
        token_entry = ttk.Entry(deploy_frame, textvariable=self.deploy_token, width=50, show="*")
        token_entry.grid(row=2, column=1, sticky="ew", padx=4, pady=2)

        ttk.Label(deploy_frame, text="创建 Token: GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens",
                  foreground="#888", font=("", 8)).grid(row=3, column=1, sticky="w", padx=4, pady=(0, 4))

        # 部署说明
        note_frame = ttk.LabelFrame(f, text="使用说明")
        note_frame.grid(row=4, column=0, columnspan=2, sticky="ew", padx=8, pady=4)

        notes = [
            "1. 在 GitHub 创建一个新仓库（如 my-brand-site）",
            "2. 在仓库 Settings → Pages 中，Source 选择 GitHub Actions 或你设置的分支",
            "3. 创建一个 Personal Access Token（需要 repo 权限）",
            "4. 填入上方仓库 URL（如 https://github.com/你的用户名/仓库名.git）和 Token",
            "5. 点击底部「🚀 一键生成并发布」，网站自动部署上线",
            "6. 访问 https://你的用户名.github.io/仓库名/ 即可看到网站",
        ]
        for i, note in enumerate(notes):
            ttk.Label(note_frame, text=note, foreground="#555", font=("", 9)).grid(
                row=i, column=0, columnspan=2, sticky="w", padx=8, pady=1)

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
        # 支持多语言对象: 如果是 dict，返回 JSON 字符串供编辑
        if isinstance(d, dict):
            return json.dumps(d, ensure_ascii=False)
        return d if isinstance(d, (str, bool, int, float, list)) else ""

    def _set_nested_i18n(self, path: str, raw_value: str):
        """设置嵌套值，自动识别多语言 JSON 对象"""
        raw = raw_value.strip()
        if raw.startswith("{") and raw.endswith("}"):
            try:
                obj = json.loads(raw)
                if isinstance(obj, dict):
                    self._set_nested(path, obj)
                    return
            except Exception:
                pass
        self._set_nested(path, raw)

    def _add_field(self, parent, label: str, config_path: str, row: int):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=4, pady=2)
        var = tk.StringVar(value=str(self._get_nested(config_path) or ""))
        entry = ttk.Entry(parent, textvariable=var)
        entry.grid(row=row, column=1, sticky="ew", padx=4, pady=2)
        entry.config_path = config_path
        entry.var = var
        entry.is_i18n = True

    def _add_file_field(self, parent, label: str, config_path: str, row: int, filetypes: list):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=4, pady=2)
        var = tk.StringVar(value=str(self._get_nested(config_path) or ""))
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=1, sticky="ew", padx=4, pady=2)
        entry = ttk.Entry(frame, textvariable=var)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entry.config_path = config_path
        entry.var = var
        entry.is_i18n = False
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

    def _fmt_i18n(self, val):
        """将值格式化为适合输入框显示的字符串"""
        if isinstance(val, dict):
            return json.dumps(val, ensure_ascii=False)
        return str(val) if val is not None else ""

    def _parse_i18n(self, raw: str):
        """解析输入框中的字符串，自动识别多语言 JSON 对象"""
        raw = raw.strip()
        if raw.startswith("{") and raw.endswith("}"):
            try:
                obj = json.loads(raw)
                if isinstance(obj, dict):
                    return obj
            except Exception:
                pass
        return raw

    def _add_product_row(self, data: dict = None):
        if data is None:
            data = {"name": "", "category": "", "price": "", "image": "", "description": ""}
        idx = len(self.config["products"]) + 1
        row_frame = ttk.Frame(self.product_inner)
        row_frame.pack(fill=tk.X, padx=4, pady=2)

        ttk.Label(row_frame, text=f"#{idx}", width=3).pack(side=tk.LEFT)
        name_var = tk.StringVar(value=self._fmt_i18n(data.get("name", "")))
        ttk.Entry(row_frame, textvariable=name_var, width=14).pack(side=tk.LEFT, padx=2)
        cat_var = tk.StringVar(value=self._fmt_i18n(data.get("category", "")))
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
        # i18n
        i18n = self.config.get("i18n", {})
        self.i18n_default.set(i18n.get("defaultLanguage", "en"))
        self.i18n_langs_var.set(", ".join(i18n.get("languages", ["en", "zh"])))

        # 产品分类
        self.categories_var.set(", ".join(self._fmt_i18n(c) for c in self.config.get("productCategories", [])))

        # 产品列表
        for p in self.config.get("products", []):
            self._add_product_row(p.copy())

        # 品牌故事文本
        about = self.config.get("about", {})
        paragraphs = about.get("paragraphs", [])
        text = "\n".join(self._fmt_i18n(p) for p in paragraphs)
        self.about_text.delete("1.0", tk.END)
        self.about_text.insert("1.0", text)

    def _collect_from_ui(self):
        """从 UI 收集配置数据"""
        # i18n
        self.config["i18n"] = {
            "defaultLanguage": self.i18n_default.get(),
            "languages": [s.strip() for s in self.i18n_langs_var.get().split(",") if s.strip()]
        }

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
                if getattr(w, 'is_i18n', False):
                    self._set_nested_i18n(w.config_path, val)
                else:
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
                "name": self._parse_i18n(row["name"].get()),
                "category": self._parse_i18n(row["category"].get()),
                "price": row["price"].get(),
            })
            # 保留原图片路径
            if row["orig_data"].get("image"):
                products[-1]["image"] = row["image"].get() or row["orig_data"]["image"]
            else:
                products[-1]["image"] = row["image"].get()
            # 保留原描述（支持多语言）
            orig_desc = row["orig_data"].get("description")
            if orig_desc:
                products[-1]["description"] = orig_desc
        self.config["products"] = products

        # 分类
        cats = [self._parse_i18n(c.strip()) for c in self.categories_var.get().split(",") if c.strip()]
        if not cats:
            cats = ["All"]
        self.config["productCategories"] = cats

        # 品牌故事
        about_text = self.about_text.get("1.0", tk.END).strip()
        paragraphs = [self._parse_i18n(p.strip()) for p in about_text.split("\n") if p.strip()]
        if "about" not in self.config:
            self.config["about"] = {}
        self.config["about"]["paragraphs"] = paragraphs

    # ============ 生成 & 部署 ============

    def _on_generate(self):
        """仅生成网站到本地"""
        self._do_generate(deploy=False)

    def _on_generate_and_deploy(self):
        """生成网站并部署到 GitHub Pages"""
        self._do_generate(deploy=True)

    def _do_generate(self, deploy: bool):
        """核心生成逻辑"""
        # 验证部署参数
        if deploy:
            repo_url = self.deploy_repo.get().strip()
            token = self.deploy_token.get().strip()
            if not repo_url:
                messagebox.showwarning("缺少信息",
                    "要一键部署，请先在「输出」标签页填写 GitHub 仓库 URL。\n"
                    "如果暂时不想部署，请点击「📁 仅生成网站」。")
                return
            if not token:
                messagebox.showwarning("缺少信息",
                    "要一键部署，请先在「输出」标签页填写 GitHub Token。\n"
                    "获取方式: GitHub → Settings → Developer settings → Personal access tokens")
                return

        self.status_text.set("正在收集配置...")
        self.deploy_btn.config(state="disabled")
        self.root.update_idletasks()

        self._collect_from_ui()

        # 保存部署配置
        self.deploy_cfg = {
            "repo_url": self.deploy_repo.get().strip(),
            "branch": self.deploy_branch.get().strip() or "gh-pages",
            "token": self.deploy_token.get().strip(),
        }
        save_deploy_config(self.deploy_cfg)

        output_dir = Path(self.output_dir.get())

        def _run():
            success, errors, warnings = core.generate_site(self.config, output_dir)

            def _done():
                if not success:
                    msg = "生成失败！\n\n" + "\n".join(f"  ✕ {e}" for e in errors)
                    self.status_text.set("❌ 生成失败")
                    self.deploy_btn.config(state="normal")
                    messagebox.showerror("生成失败", msg)
                    return

                if warnings:
                    warn_msg = "\n".join(f"  - {w}" for w in warnings[:10])
                else:
                    warn_msg = ""

                if deploy:
                    # 开始部署
                    self.status_text.set("正在部署到 GitHub Pages...")
                    self.root.update_idletasks()

                    dep_ok, dep_msg = deploy_to_github(
                        str(output_dir),
                        self.deploy_cfg["repo_url"],
                        self.deploy_cfg["branch"],
                        self.deploy_cfg["token"]
                    )

                    if dep_ok:
                        pages_url = get_github_pages_url(self.deploy_cfg["repo_url"])
                        msg = f"✅ 网站已生成并发布成功！\n\n"
                        if warn_msg:
                            msg += f"⚠ 警告:\n{warn_msg}\n\n"
                        msg += f"🌐 访问地址:\n{pages_url or '请到仓库 Settings → Pages 查看'}\n\n"
                        msg += "注意：首次部署后 GitHub Pages 可能需要 1-2 分钟生效。"
                        self.status_text.set(f"✅ 已发布 → {pages_url or 'GitHub Pages'}")
                        self.deploy_btn.config(state="normal")
                        messagebox.showinfo("发布成功", msg)
                    else:
                        msg = f"网站已生成，但部署失败：\n\n{dep_msg}\n\n"
                        msg += f"本地文件在: {output_dir}"
                        self.status_text.set("⚠ 生成成功，部署失败")
                        self.deploy_btn.config(state="normal")
                        messagebox.showwarning("部署失败", msg)
                else:
                    msg = "网站生成成功！\n\n"
                    msg += f"输出目录：{output_dir}\n"
                    if warn_msg:
                        msg += f"\n⚠ 警告:\n{warn_msg}"
                    self.status_text.set(f"✅ 生成成功 → {output_dir}")
                    self.deploy_btn.config(state="normal")
                    if messagebox.askyesno("生成成功", msg + "\n\n是否打开输出目录？"):
                        os.startfile(str(output_dir))

            self.root.after(0, _done)

        threading.Thread(target=_run, daemon=True).start()


def main():
    root = tk.Tk()
    app = ConfiguratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
