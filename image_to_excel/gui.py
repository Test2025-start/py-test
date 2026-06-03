import tkinter as tk
from tkinter import filedialog, messagebox
import os
try:
    from image_to_excel.core import import_images_to_excel
except ImportError:
    from core import import_images_to_excel


class ImageToExcelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片批量导入Excel工具 — 嵌入单元格模式")
        self.root.geometry("540x480")
        self.root.resizable(False, False)

        self.image_dir = ""
        self.output_excel = ""

        self.create_widgets()

    def create_widgets(self):
        row_idx = 0
        pad_x = 12
        pad_y = 7

        # ── 图片目录 ─────────────────────────────────────────
        tk.Label(self.root, text="图片目录:").grid(
            row=row_idx, column=0, padx=pad_x, pady=pad_y, sticky=tk.W
        )
        self.dir_entry = tk.Entry(self.root, width=44)
        self.dir_entry.grid(row=row_idx, column=1, padx=pad_x, pady=pad_y)
        tk.Button(self.root, text="浏览", command=self.browse_dir).grid(
            row=row_idx, column=2, padx=pad_x, pady=pad_y
        )
        row_idx += 1

        # ── 输出 Excel ───────────────────────────────────────
        tk.Label(self.root, text="输出Excel:").grid(
            row=row_idx, column=0, padx=pad_x, pady=pad_y, sticky=tk.W
        )
        self.excel_entry = tk.Entry(self.root, width=44)
        self.excel_entry.grid(row=row_idx, column=1, padx=pad_x, pady=pad_y)
        tk.Button(self.root, text="保存", command=self.save_excel).grid(
            row=row_idx, column=2, padx=pad_x, pady=pad_y
        )
        row_idx += 1

        # ── 分隔线 ───────────────────────────────────────────
        ttk_sep = tk.Label(self.root, text="─" * 56, fg="#ccc")
        ttk_sep.grid(row=row_idx, column=0, columnspan=3, padx=pad_x, pady=(6, 0))
        row_idx += 1

        # ── 图片显示像素 ─────────────────────────────────────
        # 标题行
        tk.Label(self.root, text="图片显示像素",
                 fg="#1a73e8", font=("Microsoft YaHei", 9, "bold")).grid(
            row=row_idx, column=0, columnspan=2, padx=pad_x, pady=(pad_y, 0), sticky=tk.W
        )
        row_idx += 1

        # 宽度
        tk.Label(self.root, text="  宽度(px):", fg="#333").grid(
            row=row_idx, column=0, padx=pad_x, pady=pad_y, sticky=tk.W
        )
        self.width_entry = tk.Entry(self.root, width=10)
        self.width_entry.grid(row=row_idx, column=1, padx=pad_x, pady=pad_y, sticky=tk.W)
        tk.Label(self.root,
                 text="（留空 = 使用原图宽度）",
                 fg="#888", font=("Microsoft YaHei", 8)).grid(
            row=row_idx, column=1, padx=(80, 0), pady=pad_y, sticky=tk.W
        )
        row_idx += 1

        # 高度
        tk.Label(self.root, text="  高度(px):", fg="#333").grid(
            row=row_idx, column=0, padx=pad_x, pady=pad_y, sticky=tk.W
        )
        self.height_entry = tk.Entry(self.root, width=10)
        self.height_entry.grid(row=row_idx, column=1, padx=pad_x, pady=pad_y, sticky=tk.W)
        tk.Label(self.root,
                 text="（留空 = 使用原图高度）",
                 fg="#888", font=("Microsoft YaHei", 8)).grid(
            row=row_idx, column=1, padx=(80, 0), pady=pad_y, sticky=tk.W
        )
        row_idx += 1

        # ── 分隔线 ───────────────────────────────────────────
        tk.Label(self.root, text="─" * 56, fg="#ccc").grid(
            row=row_idx, column=0, columnspan=3, padx=pad_x, pady=(6, 0)
        )
        row_idx += 1

        # ── 排版设置 ─────────────────────────────────────────
        tk.Label(self.root, text="排版设置",
                 fg="#1a73e8", font=("Microsoft YaHei", 9, "bold")).grid(
            row=row_idx, column=0, columnspan=2, padx=pad_x, pady=(pad_y, 0), sticky=tk.W
        )
        row_idx += 1

        # 每行列数
        tk.Label(self.root, text="  每行列数:", fg="#333").grid(
            row=row_idx, column=0, padx=pad_x, pady=pad_y, sticky=tk.W
        )
        self.columns_entry = tk.Entry(self.root, width=10)
        self.columns_entry.grid(row=row_idx, column=1, padx=pad_x, pady=pad_y, sticky=tk.W)
        self.columns_entry.insert(0, "6")
        tk.Label(self.root,
                 text="（默认 6 列）",
                 fg="#888", font=("Microsoft YaHei", 8)).grid(
            row=row_idx, column=1, padx=(80, 0), pady=pad_y, sticky=tk.W
        )
        row_idx += 1

        # 水平间距
        tk.Label(self.root, text="  水平间距(px):", fg="#333").grid(
            row=row_idx, column=0, padx=pad_x, pady=pad_y, sticky=tk.W
        )
        self.spacing_x_entry = tk.Entry(self.root, width=10)
        self.spacing_x_entry.grid(row=row_idx, column=1, padx=pad_x, pady=pad_y, sticky=tk.W)
        self.spacing_x_entry.insert(0, "5")
        tk.Label(self.root,
                 text="（图片左右间隙）",
                 fg="#888", font=("Microsoft YaHei", 8)).grid(
            row=row_idx, column=1, padx=(80, 0), pady=pad_y, sticky=tk.W
        )
        row_idx += 1

        # 垂直间距
        tk.Label(self.root, text="  垂直间距(px):", fg="#333").grid(
            row=row_idx, column=0, padx=pad_x, pady=pad_y, sticky=tk.W
        )
        self.spacing_y_entry = tk.Entry(self.root, width=10)
        self.spacing_y_entry.grid(row=row_idx, column=1, padx=pad_x, pady=pad_y, sticky=tk.W)
        self.spacing_y_entry.insert(0, "5")
        tk.Label(self.root,
                 text="（图片上下间隙）",
                 fg="#888", font=("Microsoft YaHei", 8)).grid(
            row=row_idx, column=1, padx=(80, 0), pady=pad_y, sticky=tk.W
        )
        row_idx += 1

        # ── 开始按钮 ─────────────────────────────────────────
        self.start_button = tk.Button(
            self.root, text="开始导入",
            command=self.start_import,
            bg="#4CAF50", fg="white",
            font=("Microsoft YaHei", 11, "bold"),
            width=15, height=1,
        )
        self.start_button.grid(row=row_idx, column=0, columnspan=3, padx=pad_x, pady=(18, 5))
        row_idx += 1

        # ── 状态标签 ─────────────────────────────────────────
        self.status_label = tk.Label(
            self.root, text="就绪 — 选择图片目录和输出路径后点击「开始导入」",
            fg="#555", wraplength=500,
        )
        self.status_label.grid(row=row_idx, column=0, columnspan=3, padx=pad_x, pady=(0, 10))

    # ── 回调：选择目录 ───────────────────────────────────────
    def browse_dir(self):
        directory = filedialog.askdirectory(title="选择图片所在目录")
        if directory:
            self.image_dir = directory
            self.dir_entry.delete(0, tk.END)
            self.dir_entry.insert(0, self.image_dir)

    # ── 回调：选择保存路径 ───────────────────────────────────
    def save_excel(self):
        path = filedialog.asksaveasfilename(
            title="保存 Excel 文件",
            defaultextension=".xlsx",
            filetypes=[("Excel 文件", "*.xlsx"), ("所有文件", "*.*")],
        )
        if path:
            self.output_excel = path
            self.excel_entry.delete(0, tk.END)
            self.excel_entry.insert(0, self.output_excel)

    # ── 回调：开始导入 ───────────────────────────────────────
    def start_import(self):
        if not self.image_dir:
            messagebox.showerror("错误", "请先选择图片目录")
            return
        if not self.output_excel:
            messagebox.showerror("错误", "请先选择输出 Excel 文件路径")
            return

        # 解析数值参数（空值 → None → 使用原图尺寸）
        def parse_int_or_none(entry_val):
            val = entry_val.strip()
            if val == "":
                return None
            try:
                i = int(val)
                return i if i > 0 else None
            except ValueError:
                raise ValueError(f"「{val}」不是有效的整数，请输入数字或留空")

        try:
            image_width = parse_int_or_none(self.width_entry.get())
            image_height = parse_int_or_none(self.height_entry.get())
            columns = parse_int_or_none(self.columns_entry.get())
            spacing_x = parse_int_or_none(self.spacing_x_entry.get())
            spacing_y = parse_int_or_none(self.spacing_y_entry.get())

            if columns is None:
                columns = 6
            if spacing_x is None:
                spacing_x = 5
            if spacing_y is None:
                spacing_y = 5

        except ValueError as e:
            messagebox.showerror("参数错误", str(e))
            return

        # 禁用按钮，开始导入
        self.start_button.config(state=tk.DISABLED, text="导入中…")
        self.status_label.config(text="正在导入图片，请稍候…", fg="blue")
        self.root.update()

        # 进度回调
        def on_progress(current, total, filename):
            self.status_label.config(
                text=f"正在处理: {filename}  ({current}/{total})",
                fg="blue",
            )
            self.root.update()

        try:
            success = import_images_to_excel(
                image_dir=self.image_dir,
                output_excel=self.output_excel,
                image_width=image_width,
                image_height=image_height,
                columns=columns,
                spacing_x=spacing_x,
                spacing_y=spacing_y,
                progress_callback=on_progress,
            )

            if success:
                pixel_info = (
                    f"{image_width}x{image_height}px"
                    if image_width and image_height
                    else "原图尺寸"
                )
                self.status_label.config(
                    text=f"导入完成！像素: {pixel_info} | "
                         f"列数: {columns} | 间距: {spacing_x}/{spacing_y}px\n"
                         f"保存位置: {self.output_excel}",
                    fg="green",
                )
                messagebox.showinfo("成功",
                    f"图片已成功导入!\n\n"
                    f"显示像素: {pixel_info}\n"
                    f"列数: {columns} | 水平间距: {spacing_x}px | 垂直间距: {spacing_y}px\n"
                    f"保存位置: {self.output_excel}"
                )
            else:
                self.status_label.config(text="导入失败 — 未找到图片文件", fg="red")
                messagebox.showerror("失败", "未在指定目录中找到图片文件")
        except Exception as e:
            self.status_label.config(text=f"导入失败: {e}", fg="red")
            messagebox.showerror("错误", f"导入过程中出错:\n{e}")
        finally:
            self.start_button.config(state=tk.NORMAL, text="开始导入")


def main():
    root = tk.Tk()
    app = ImageToExcelApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
