import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk as _ttk  # noqa: F401 — 仅用于 Combobox（兼容性导入）
import os
import threading
try:
    from image_to_excel.core import import_images_to_excel
    from image_to_excel.pdf_generator import generate_pdf_catalog
except ImportError:
    from core import import_images_to_excel
    from pdf_generator import generate_pdf_catalog


PAD_X = 12
PAD_Y = 6
BTN_W = 6          # 浏览/保存按钮宽度
ENTRY_W = 50       # 路径输入框宽度
FIELD_ENTRY_W = 16 # 参数输入框宽度

LABEL_FONT = ("Microsoft YaHei", 9)
TIP_FONT = ("Microsoft YaHei", 8)


class ImageToExcelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片批量导入Excel工具")
        self.root.geometry("620x640")
        self.root.resizable(False, False)
        self.image_dir = ""
        self.output_excel = ""
        self.create_widgets()

    # ═══════════════ 布局辅助 ═══════════════
    def _label(self, r, c, text):
        tk.Label(self.root, text=text, font=LABEL_FONT,
                 anchor=tk.W).grid(row=r, column=c,
                                   padx=PAD_X, pady=PAD_Y, sticky=tk.W)

    def _field(self, r, c, default="", tip=""):
        e = tk.Entry(self.root, width=FIELD_ENTRY_W)
        e.grid(row=r, column=c, padx=(0, PAD_Y), pady=PAD_Y,
               sticky=tk.W)
        if default:
            e.insert(0, default)
        if tip:
            tk.Label(self.root, text=tip, fg="#999", font=TIP_FONT).grid(
                row=r, column=c + 1, sticky=tk.W, padx=(2, 0))
        return e

    # ═══════════════ 界面构建 ═══════════════
    def create_widgets(self):
        r = 0

        # ── 图片目录 ────────────────────────
        self._label(r, 0, "图片目录:")
        self.dir_entry = tk.Entry(self.root, width=ENTRY_W)
        self.dir_entry.grid(row=r, column=1, columnspan=2,
                            padx=(0, PAD_X), pady=PAD_Y, sticky=tk.EW)
        tk.Button(self.root, text="浏览", command=self.browse_dir,
                  width=BTN_W).grid(row=r, column=3,
                                    padx=PAD_X, pady=PAD_Y)
        r += 1

        # ── 输出 Excel ──────────────────────
        self._label(r, 0, "输出Excel:")
        self.excel_entry = tk.Entry(self.root, width=ENTRY_W)
        self.excel_entry.grid(row=r, column=1, columnspan=2,
                              padx=(0, PAD_X), pady=PAD_Y, sticky=tk.EW)
        tk.Button(self.root, text="保存", command=self.save_excel,
                  width=BTN_W).grid(row=r, column=3,
                                    padx=PAD_X, pady=PAD_Y)
        r += 1

        # ── 分隔线 ──────────────────────────
        sep = "─" * 68
        tk.Label(self.root, text=sep, fg="#ddd",
                 font=("Microsoft YaHei", 7)).grid(
            row=r, column=0, columnspan=4, padx=PAD_X, pady=(6, 0),
            sticky=tk.W)
        r += 1

        # ── 尺寸参数 ────────────────────────
        self._label(r, 0, "显示宽度(px):")
        self.width_entry = self._field(r, 1, tip="留空=原图宽度")
        r += 1

        self._label(r, 0, "显示高度(px):")
        self.height_entry = self._field(r, 1, tip="留空=原图高度")
        r += 1

        # ── 排版参数 ────────────────────────
        self._label(r, 0, "每行列数:")
        self.columns_entry = self._field(r, 1, default="6", tip="默认6列")
        r += 1

        self._label(r, 0, "水平间距(px):")
        self.spacing_x_entry = self._field(r, 1, default="5", tip="0=无间隔")
        r += 1

        self._label(r, 0, "垂直间距(px):")
        self.spacing_y_entry = self._field(r, 1, default="5", tip="0=无间隔")
        r += 1

        # ── 序号设置 ────────────────────────
        self._label(r, 0, "起始编码:")
        self.start_seq_entry = self._field(r, 1, default="A1", tip="如 A1 或 ABC19")
        r += 1

        # ── 编号位置 ────────────────────────
        self._label(r, 0, "编号位置:")
        self.label_pos_var = tk.StringVar(value="上方")
        pos_combo = _ttk.Combobox(
            self.root, textvariable=self.label_pos_var,
            values=["上方", "下方"], width=FIELD_ENTRY_W - 2,
            state="readonly",
        )
        pos_combo.grid(row=r, column=1, padx=(0, PAD_Y), pady=PAD_Y, sticky=tk.W)
        tk.Label(self.root, text="默认图片上方", fg="#999", font=TIP_FONT).grid(
            row=r, column=2, sticky=tk.W, padx=(2, 0))
        r += 1

        # ── 间隔行列数设置 ─────────────────
        self._label(r, 0, "间隔列数:")
        self.spacer_cols_entry = self._field(r, 1, default="1", tip="空白列数(默认1)")
        r += 1

        self._label(r, 0, "间隔行数:")
        self.spacer_rows_entry = self._field(r, 1, default="1", tip="空白行数(默认1)")
        r += 1

        # ── PDF/打印设置 ────────────────────
        self.fit_page_var = tk.BooleanVar(value=True)
        cb1 = tk.Checkbutton(
            self.root,
            text="将所有列调整为一页宽度 (PDF导出时自动缩放)",
            variable=self.fit_page_var,
            font=LABEL_FONT, anchor=tk.W,
        )
        cb1.grid(row=r, column=0, columnspan=4, padx=PAD_X,
                 pady=(10, 0), sticky=tk.W)
        r += 1

        self.orientation_var = tk.BooleanVar(value=True)
        cb2 = tk.Checkbutton(
            self.root,
            text="自动横向 / 纵向 (列数多时自动切换横向纸张)",
            variable=self.orientation_var,
            font=LABEL_FONT, anchor=tk.W,
        )
        cb2.grid(row=r, column=0, columnspan=4, padx=PAD_X,
                 pady=(2, 0), sticky=tk.W)
        r += 1

        # ── PDF 设置 ────────────────────────
        self.pdf_var = tk.BooleanVar(value=True)
        cb_pdf = tk.Checkbutton(
            self.root,
            text="同时生成 PDF 目录",
            variable=self.pdf_var,
            font=LABEL_FONT, anchor=tk.W,
        )
        cb_pdf.grid(row=r, column=0, columnspan=4, padx=PAD_X,
                    pady=(8, 0), sticky=tk.W)
        r += 1

        self._label(r, 0, "PDF 标题:")
        self.pdf_title_entry = self._field(r, 1, default="Catalog", tip="红色标题栏文字")
        r += 1

        # ── 执行按钮 ────────────────────────
        btn_frame = tk.Frame(self.root)
        btn_frame.grid(row=r, column=0, columnspan=4, pady=(14, 2))

        self.start_btn = tk.Button(
            btn_frame,
            text="▶  开 始 导 入  ◀",
            command=self.start_import,
            bg="#2196F3", fg="white",
            font=("Microsoft YaHei", 12, "bold"),
            width=26, height=1, bd=1,
            activebackground="#1976D2",
        )
        self.start_btn.pack()
        r += 1

        # ── 状态栏 ──────────────────────────
        self.status_label = tk.Label(
            self.root,
            text="就绪 — 选择目录和输出路径后点击上方按钮",
            fg="#666", wraplength=580, font=TIP_FONT,
        )
        self.status_label.grid(row=r, column=0, columnspan=4,
                                padx=PAD_X, pady=(0, 10))

    # ═══════════════ 回调 ═══════════════
    def browse_dir(self):
        d = filedialog.askdirectory(title="选择图片所在目录")
        if d:
            self.image_dir = d
            self.dir_entry.delete(0, tk.END)
            self.dir_entry.insert(0, d)

    def save_excel(self):
        p = filedialog.asksaveasfilename(
            title="保存 Excel 文件", defaultextension=".xlsx",
            filetypes=[("Excel 文件", "*.xlsx"), ("所有文件", "*.*")],
        )
        if p:
            self.output_excel = p
            self.excel_entry.delete(0, tk.END)
            self.excel_entry.insert(0, p)

    def start_import(self):
        if not self.image_dir:
            messagebox.showerror("错误", "请先选择图片目录")
            return
        if not self.output_excel:
            messagebox.showerror("错误", "请先选择输出 Excel 文件路径")
            return

        def p(v):
            v = v.strip()
            if v == "":
                return None
            try:
                i = int(v)
                return i if i >= 0 else None
            except ValueError:
                raise ValueError(f"「{v}」不是有效整数")

        try:
            iw = p(self.width_entry.get())
            ih = p(self.height_entry.get())
            cols = p(self.columns_entry.get()) or 6
            sx = p(self.spacing_x_entry.get())
            sy = p(self.spacing_y_entry.get())
            if sx is None: sx = 5
            if sy is None: sy = 5
            fit_page = self.fit_page_var.get()
            auto_ori = self.orientation_var.get()
            import re
            start_seq = self.start_seq_entry.get().strip()
            if not start_seq:
                start_seq = "A1"
            if not re.match(r'^[A-Za-z]+\d+$', start_seq):
                raise ValueError(f"「{start_seq}」格式无效，应为如 A1、ABC19 格式")
            gen_pdf = self.pdf_var.get()
            pdf_title = self.pdf_title_entry.get().strip() or "Catalog"

            # 编号位置
            lp_raw = self.label_pos_var.get()
            label_position = "above" if lp_raw == "上方" else "below"

            # 间隔行列数
            spc_cols = p(self.spacer_cols_entry.get())
            spc_rows = p(self.spacer_rows_entry.get())
            if spc_cols is None: spc_cols = 1
            if spc_rows is None: spc_rows = 1
            if spc_cols < 0: spc_cols = 0
            if spc_rows < 0: spc_rows = 0
        except ValueError as e:
            messagebox.showerror("参数错误", str(e))
            return

        self.start_btn.config(state=tk.DISABLED, text="导入中…")
        self.status_label.config(text="正在导入…", fg="blue")
        self.root.update()

        # ── 线程安全的进度回调 ──────────────────
        def prog(cur, tot, fn):
            self.root.after(0, lambda: self.status_label.config(
                text=f"{cur}/{tot}: {fn}", fg="blue"))
            self.root.after(0, lambda: self.root.update_idletasks())

        def _do_work():
            """在后台线程中执行耗时操作"""
            try:
                # ── 生成 Excel ─────────────────────────
                ok = import_images_to_excel(
                    image_dir=self.image_dir,
                    output_excel=self.output_excel,
                    image_width=iw, image_height=ih,
                    columns=cols,
                    spacing_x=sx, spacing_y=sy,
                    fit_columns_to_page=fit_page,
                    auto_orientation=auto_ori,
                    progress_callback=prog,
                    start_sequence=start_seq,
                    label_position=label_position,
                    spacer_cols=spc_cols, spacer_rows=spc_rows,
                )
                if not ok:
                    self.root.after(0, lambda: self._on_fail("失败 — 未找到图片",
                        "未找到图片文件"))
                    return

                # ── 生成 PDF ───────────────────────────
                pdf_path = None
                if gen_pdf:
                    base, _ = os.path.splitext(self.output_excel)
                    pdf_path = base + ".pdf"
                    self.root.after(0, lambda: (
                        self.status_label.config(text="正在生成 PDF...", fg="blue"),
                        self.root.update_idletasks()
                    ))
                    generate_pdf_catalog(
                        image_dir=self.image_dir,
                        output_pdf=pdf_path,
                        columns=cols,
                        title=pdf_title,
                        start_sequence=start_seq,
                        progress_callback=prog,
                        label_position=label_position,
                    )

                # ── 完成回调（主线程） ──────────────────
                self.root.after(0, lambda: self._on_success(
                    iw, ih, cols, sx, sy, start_seq,
                    label_position, spc_cols, spc_rows,
                    fit_page, auto_ori, gen_pdf, pdf_path))

            except Exception as e:
                self.root.after(0, lambda: self._on_fail(f"失败: {e}", str(e)))

        # 启动后台线程
        threading.Thread(target=_do_work, daemon=True).start()

    def _on_success(self, iw, ih, cols, sx, sy, start_seq,
                    label_position, spc_cols, spc_rows,
                    fit_page, auto_ori, gen_pdf, pdf_path):
        """操作完成后在主线程更新UI"""
        try:
            px = f"{iw}x{ih}px" if iw and ih else "原图尺寸"
            page_info = ""
            if fit_page:
                page_info += " | 适应页宽"
            if auto_ori:
                total_w = cols * ((iw or 0) + sx)
                ori = "横向" if total_w > 700 else "纵向"
                page_info += f" | 自动{ori}"

            files_info = f"Excel: {self.output_excel}"
            if pdf_path:
                files_info += f"\nPDF: {pdf_path}"

            pos_text = "上方" if label_position == "above" else "下方"
            self.status_label.config(
                text=f"完成! {px} | {cols}列 | {pos_text} | "
                     f"起始{start_seq} | 间隔{spc_cols}列/{spc_rows}行{page_info}",
                fg="green")
            messagebox.showinfo(
                "成功",
                f"导入完成!\n\n像素: {px}\n"
                f"列数: {cols} | 间距: {sx}/{sy}px\n"
                f"编号位置: {pos_text}\n"
                f"间隔列/行: {spc_cols}/{spc_rows}\n"
                f"起始编码: {start_seq}\n"
                f"适应页宽: {'是' if fit_page else '否'}\n"
                f"自动方向: {'是' if auto_ori else '否'}\n"
                f"生成PDF: {'是' if gen_pdf else '否'}\n\n"
                f"{files_info}")
        finally:
            self.start_btn.config(state=tk.NORMAL, text="▶  开 始 导 入  ◀")

    def _on_fail(self, status_msg, msgbox_msg):
        """失败时在主线程更新UI"""
        try:
            self.status_label.config(text=status_msg, fg="red")
            messagebox.showerror("错误", msgbox_msg)
        finally:
            self.start_btn.config(state=tk.NORMAL, text="▶  开 始 导 入  ◀")


def main():
    root = tk.Tk()
    ImageToExcelApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
