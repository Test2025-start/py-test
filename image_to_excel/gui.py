import tkinter as tk
from tkinter import filedialog, messagebox
import os
from core import import_images_to_excel

class ImageToExcelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("图片批量导入Excel工具")
        self.root.geometry("500x300")
        
        self.image_dir = ""
        self.output_excel = ""
        self.image_width = 100
        self.image_height = 100
        
        self.create_widgets()
    
    def create_widgets(self):
        # 图片目录选择
        tk.Label(self.root, text="图片目录:").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        self.dir_entry = tk.Entry(self.root, width=40)
        self.dir_entry.grid(row=0, column=1, padx=10, pady=10)
        tk.Button(self.root, text="浏览", command=self.browse_dir).grid(row=0, column=2, padx=10, pady=10)
        
        # 输出Excel文件
        tk.Label(self.root, text="输出Excel:").grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        self.excel_entry = tk.Entry(self.root, width=40)
        self.excel_entry.grid(row=1, column=1, padx=10, pady=10)
        tk.Button(self.root, text="保存", command=self.save_excel).grid(row=1, column=2, padx=10, pady=10)
        
        # 图片尺寸设置
        tk.Label(self.root, text="图片宽度:").grid(row=2, column=0, padx=10, pady=10, sticky=tk.W)
        self.width_entry = tk.Entry(self.root, width=10)
        self.width_entry.grid(row=2, column=1, padx=10, pady=10, sticky=tk.W)
        self.width_entry.insert(0, "100")
        
        tk.Label(self.root, text="图片高度:").grid(row=3, column=0, padx=10, pady=10, sticky=tk.W)
        self.height_entry = tk.Entry(self.root, width=10)
        self.height_entry.grid(row=3, column=1, padx=10, pady=10, sticky=tk.W)
        self.height_entry.insert(0, "100")
        
        # 开始按钮
        self.start_button = tk.Button(self.root, text="开始导入", command=self.start_import, bg="green", fg="white")
        self.start_button.grid(row=4, column=1, padx=10, pady=20)
        
        # 状态标签
        self.status_label = tk.Label(self.root, text="", fg="blue")
        self.status_label.grid(row=5, column=0, columnspan=3, padx=10, pady=10)
    
    def browse_dir(self):
        self.image_dir = filedialog.askdirectory()
        self.dir_entry.delete(0, tk.END)
        self.dir_entry.insert(0, self.image_dir)
    
    def save_excel(self):
        self.output_excel = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*")]
        )
        self.excel_entry.delete(0, tk.END)
        self.excel_entry.insert(0, self.output_excel)
    
    def start_import(self):
        if not self.image_dir:
            messagebox.showerror("错误", "请选择图片目录")
            return
        
        if not self.output_excel:
            messagebox.showerror("错误", "请选择输出Excel文件")
            return
        
        try:
            self.image_width = int(self.width_entry.get())
            self.image_height = int(self.height_entry.get())
        except ValueError:
            messagebox.showerror("错误", "请输入有效的尺寸数值")
            return
        
        self.status_label.config(text="正在导入图片...")
        self.root.update()
        
        try:
            success = import_images_to_excel(
                self.image_dir, 
                self.output_excel, 
                self.image_width, 
                self.image_height
            )
            
            if success:
                self.status_label.config(text="导入完成！")
                messagebox.showinfo("成功", f"图片已成功导入到 {self.output_excel}")
            else:
                self.status_label.config(text="导入失败")
                messagebox.showerror("错误", "导入失败")
        except Exception as e:
            self.status_label.config(text="导入失败")
            messagebox.showerror("错误", f"导入过程中出错: {e}")

def main():
    root = tk.Tk()
    app = ImageToExcelApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()