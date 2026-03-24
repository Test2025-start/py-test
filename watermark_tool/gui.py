from __future__ import annotations  # 延迟解析类型标注，避免某些前向引用问题

import json  # 读写 GUI 参数配置文件
import threading  # 启动后台线程执行批处理，避免界面卡死
import tkinter as tk  # Tkinter 主库
from pathlib import Path  # 跨平台路径处理
from tkinter import filedialog, messagebox, ttk  # 文件选择框、消息框、ttk 组件

from PIL import Image, ImageDraw, ImageTk  # 预览图片与绘制矩形框
from watermark_tool.core import (  # 导入核心处理层函数与配置类
    AddWatermarkConfig,
    RemoveWatermarkConfig,
    add_watermark_to_image,
    get_remove_rect,
    iter_images,
    remove_watermark_from_image,
)


# GUI 主窗口类，继承 tk.Tk
class WatermarkGUI(tk.Tk):
    # 构造函数：初始化窗口与变量
    def __init__(self) -> None:
        super().__init__()  # 调用父类初始化
        self.title("批量水印工具")  # 设置窗口标题
        self.geometry("760x520")  # 设置窗口大小
        self.resizable(False, False)  # 禁止手动调整窗口大小

        self.mode_var = tk.StringVar(value="add")  # 处理模式：add/remove
        self.input_var = tk.StringVar()  # 输入目录
        self.output_var = tk.StringVar()  # 输出目录
        self.text_var = tk.StringVar(value="仅内部使用")  # 水印文本
        self.position_var = tk.StringVar(value="bottom_right")  # 水印位置
        self.opacity_var = tk.StringVar(value="0.25")  # 透明度
        self.color_var = tk.StringVar(value="255,255,255")  # RGB 颜色
        self.x_ratio_var = tk.StringVar(value="0.70")  # 去水印区域 x 比例
        self.y_ratio_var = tk.StringVar(value="0.85")  # 去水印区域 y 比例
        self.w_ratio_var = tk.StringVar(value="0.28")  # 去水印区域宽度比例
        self.h_ratio_var = tk.StringVar(value="0.12")  # 去水印区域高度比例
        self.dilate_var = tk.StringVar(value="6")  # 掩码膨胀像素
        self.inpaint_var = tk.StringVar(value="5")  # 修复半径
        self.progress_var = tk.DoubleVar(value=0.0)  # 进度条数值（0~100）
        self.status_var = tk.StringVar(value="等待开始")  # 状态文本
        self._preview_image_ref = None  # 预览图引用（防止被垃圾回收导致不显示）
        self._pause_event = threading.Event()  # 暂停控制事件
        self._pause_event.set()  # 默认允许执行（非暂停）
        self._stop_event = threading.Event()  # 停止控制事件
        self._running = False  # 当前是否有任务在运行
        self._config_path = Path(__file__).resolve().parent / "gui_config.json"  # 配置文件路径
        self._start_btn: ttk.Button | None = None  # 开始按钮引用
        self._pause_btn: ttk.Button | None = None  # 暂停/继续按钮引用
        self._stop_btn: ttk.Button | None = None  # 停止按钮引用

        self._build_ui()  # 构建界面
        self._load_config()  # 加载上次参数

    # 构建全部 UI 控件
    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=12)  # 根容器
        root.pack(fill="both", expand=True)  # 铺满窗口

        mode_frame = ttk.LabelFrame(root, text="处理模式")  # 模式选择区域
        mode_frame.pack(fill="x", pady=4)
        ttk.Radiobutton(mode_frame, text="批量添加文字水印", value="add", variable=self.mode_var, command=self._refresh_state).pack(side="left", padx=8, pady=8)
        ttk.Radiobutton(mode_frame, text="批量去除固定区域水印", value="remove", variable=self.mode_var, command=self._refresh_state).pack(side="left", padx=8, pady=8)

        io_frame = ttk.LabelFrame(root, text="输入/输出目录")  # 输入输出区域
        io_frame.pack(fill="x", pady=4)
        self._row_path(io_frame, "输入目录", self.input_var, self._pick_input, 0)  # 输入目录行
        self._row_path(io_frame, "输出目录", self.output_var, self._pick_output, 1)  # 输出目录行

        add_frame = ttk.LabelFrame(root, text="添加水印参数")  # 添加参数区域
        add_frame.pack(fill="x", pady=4)
        self.add_entries = []  # 保存 add 相关输入框引用，便于启用/禁用
        self.add_entries += self._row_entry(add_frame, "水印文本", self.text_var, 0)
        self.add_entries += self._row_entry(add_frame, "位置", self.position_var, 1)
        self.add_entries += self._row_entry(add_frame, "透明度(0~1)", self.opacity_var, 2)
        self.add_entries += self._row_entry(add_frame, "颜色(R,G,B)", self.color_var, 3)

        remove_frame = ttk.LabelFrame(root, text="去水印参数")  # 去水印参数区域
        remove_frame.pack(fill="x", pady=4)
        self.remove_entries = []  # 保存 remove 相关输入框引用，便于启用/禁用
        self.remove_entries += self._row_entry(remove_frame, "x_ratio", self.x_ratio_var, 0)
        self.remove_entries += self._row_entry(remove_frame, "y_ratio", self.y_ratio_var, 1)
        self.remove_entries += self._row_entry(remove_frame, "w_ratio", self.w_ratio_var, 2)
        self.remove_entries += self._row_entry(remove_frame, "h_ratio", self.h_ratio_var, 3)
        self.remove_entries += self._row_entry(remove_frame, "dilate_px", self.dilate_var, 4)
        self.remove_entries += self._row_entry(remove_frame, "inpaint_radius", self.inpaint_var, 5)

        action_frame = ttk.Frame(root)  # 操作按钮区域
        action_frame.pack(fill="x", pady=8)
        self._start_btn = ttk.Button(action_frame, text="开始处理", command=self._start)  # 开始按钮
        self._start_btn.pack(side="left")
        self._pause_btn = ttk.Button(action_frame, text="暂停", command=self._toggle_pause, state="disabled")  # 暂停/继续按钮
        self._pause_btn.pack(side="left", padx=8)
        self._stop_btn = ttk.Button(action_frame, text="停止", command=self._stop, state="disabled")  # 停止按钮
        self._stop_btn.pack(side="left")
        ttk.Button(action_frame, text="预览去水印区域", command=self._preview_remove_area).pack(side="left", padx=8)  # 预览按钮
        ttk.Button(action_frame, text="清空日志", command=self._clear_log).pack(side="left", padx=8)  # 清空日志按钮

        progress_frame = ttk.Frame(root)  # 进度条区域
        progress_frame.pack(fill="x", pady=2)
        self.progress = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)  # 进度条组件
        self.progress.pack(fill="x", side="left", expand=True)
        ttk.Label(progress_frame, textvariable=self.status_var, width=24).pack(side="left", padx=8)  # 状态文本标签

        log_frame = ttk.LabelFrame(root, text="日志")  # 日志显示区域
        log_frame.pack(fill="both", expand=True, pady=4)
        self.log_text = tk.Text(log_frame, height=12)  # 多行文本日志框
        self.log_text.pack(fill="both", expand=True, padx=6, pady=6)

        self._refresh_state()  # 初始化一次控件启用状态

    # 创建“目录 + 输入框 + 选择按钮”的一行
    def _row_path(self, parent: ttk.LabelFrame, title: str, var: tk.StringVar, picker, row: int) -> None:
        ttk.Label(parent, text=title, width=10).grid(row=row, column=0, padx=6, pady=6, sticky="w")  # 标题
        ttk.Entry(parent, textvariable=var, width=72).grid(row=row, column=1, padx=6, pady=6, sticky="we")  # 路径输入框
        ttk.Button(parent, text="选择", command=picker).grid(row=row, column=2, padx=6, pady=6)  # 目录选择按钮

    # 创建“标签 + 输入框”的参数行，并返回输入框引用
    def _row_entry(self, parent: ttk.LabelFrame, title: str, var: tk.StringVar, row: int):
        ttk.Label(parent, text=title, width=18).grid(row=row, column=0, padx=6, pady=4, sticky="w")  # 参数标题
        ent = ttk.Entry(parent, textvariable=var, width=36)  # 参数输入框
        ent.grid(row=row, column=1, padx=6, pady=4, sticky="w")
        return [ent]  # 返回列表，便于统一收集

    # 选择输入目录
    def _pick_input(self) -> None:
        val = filedialog.askdirectory(title="选择输入目录")  # 打开目录选择对话框
        if val:  # 用户有选择路径
            self.input_var.set(val)  # 写入输入目录变量

    # 选择输出目录
    def _pick_output(self) -> None:
        val = filedialog.askdirectory(title="选择输出目录")  # 打开目录选择对话框
        if val:  # 用户有选择路径
            self.output_var.set(val)  # 写入输出目录变量

    # 按当前模式刷新输入框启用状态
    def _refresh_state(self) -> None:
        mode = self.mode_var.get()  # 读取当前模式
        add_state = "normal" if mode == "add" else "disabled"  # add 模式启用 add 参数
        remove_state = "normal" if mode == "remove" else "disabled"  # remove 模式启用 remove 参数
        for e in self.add_entries:  # 遍历 add 输入框
            e.configure(state=add_state)  # 设置状态
        for e in self.remove_entries:  # 遍历 remove 输入框
            e.configure(state=remove_state)  # 设置状态

    # 清空日志文本
    def _clear_log(self) -> None:
        self.log_text.delete("1.0", "end")  # 删除全部日志内容

    # 追加一行日志并滚动到底部
    def _log(self, msg: str) -> None:
        self.log_text.insert("end", msg + "\n")  # 添加日志行
        self.log_text.see("end")  # 滚动到底部
        self.update_idletasks()  # 刷新界面，避免日志延迟显示

    # 点击“开始处理”后的入口
    def _start(self) -> None:
        if self._running:  # 如果已有任务在运行
            messagebox.showinfo("提示", "任务正在执行中")  # 提示用户勿重复启动
            return
        self._save_config()  # 启动前保存一次参数
        self._running = True  # 标记任务运行中
        self._pause_event.set()  # 确保非暂停状态
        self._stop_event.clear()  # 清除停止标记
        self.progress_var.set(0)  # 重置进度条
        self.status_var.set("准备处理中...")  # 更新状态文字
        if self._start_btn:  # 如果开始按钮对象存在
            self._start_btn.configure(state="disabled")  # 运行中禁用开始按钮
        if self._pause_btn:  # 如果暂停按钮对象存在
            self._pause_btn.configure(state="normal", text="暂停")  # 启用暂停按钮并显示“暂停”
        if self._stop_btn:  # 如果停止按钮对象存在
            self._stop_btn.configure(state="normal")  # 启用停止按钮
        t = threading.Thread(target=self._run, daemon=True)  # 创建后台线程执行批处理
        t.start()  # 启动线程

    # 实际批处理逻辑（在线程中执行）
    def _run(self) -> None:
        try:
            input_dir = Path(self.input_var.get().strip())  # 获取输入目录并转 Path
            output_dir = Path(self.output_var.get().strip())  # 获取输出目录并转 Path
            if not input_dir.exists():  # 输入目录不存在
                messagebox.showerror("错误", "输入目录不存在")  # 报错提示
                return
            output_dir.mkdir(parents=True, exist_ok=True)  # 确保输出目录存在

            files = list(iter_images(input_dir))  # 收集输入目录中的全部图片
            if not files:  # 没有图片可处理
                messagebox.showwarning("提示", "输入目录没有图片")  # 弹出提示
                return
            self._log(f"共发现 {len(files)} 张图片。")  # 写入日志
            total = len(files)  # 总文件数

            success = 0  # 成功计数
            fail = 0  # 失败计数
            fail_records: list[str] = []  # 失败明细列表（用于导出 txt）
            mode = self.mode_var.get()  # 当前模式 add/remove
            for idx, src in enumerate(files, start=1):  # 按序处理每个文件
                self._pause_event.wait()  # 若被暂停会阻塞在这里，直到继续
                if self._stop_event.is_set():  # 如果用户请求停止
                    self._log("任务已停止。")  # 记录日志
                    self.status_var.set("已停止")  # 更新状态
                    break  # 跳出循环结束任务
                rel = src.relative_to(input_dir)  # 计算相对路径，保留目录结构
                dst = output_dir / rel  # 拼接输出路径
                try:
                    if mode == "add":  # 添加水印模式
                        cfg = AddWatermarkConfig(  # 构造 add 配置
                            text=self.text_var.get(),
                            position=self.position_var.get(),
                            opacity=float(self.opacity_var.get()),
                            color=self._parse_color(self.color_var.get()),
                        )
                        add_watermark_to_image(src, dst, cfg)  # 调用核心添加函数
                    else:  # 去除水印模式
                        cfg = RemoveWatermarkConfig(  # 构造 remove 配置
                            x_ratio=float(self.x_ratio_var.get()),
                            y_ratio=float(self.y_ratio_var.get()),
                            w_ratio=float(self.w_ratio_var.get()),
                            h_ratio=float(self.h_ratio_var.get()),
                            dilate_px=int(self.dilate_var.get()),
                            inpaint_radius=int(self.inpaint_var.get()),
                        )
                        remove_watermark_from_image(src, dst, cfg)  # 调用核心去除函数
                    success += 1  # 成功计数+1
                    self._log(f"[成功] {src.name}")  # 写入成功日志
                except Exception as e:  # noqa: BLE001  # 单文件异常不影响其他文件处理
                    fail += 1  # 失败计数+1
                    msg = f"{src} | {e}"  # 组合失败明细
                    fail_records.append(msg)  # 收集失败记录
                    self._log(f"[失败] {src.name}: {e}")  # 写入失败日志
                pct = (idx / total) * 100  # 计算处理进度百分比
                self.progress_var.set(pct)  # 更新进度条
                self.status_var.set(f"处理中 {idx}/{total}")  # 更新状态文本
                self.update_idletasks()  # 刷新界面
            if fail_records:  # 如果存在失败记录
                failed_file = output_dir / "failed_files.txt"  # 失败清单文件路径
                failed_file.write_text("\n".join(fail_records), encoding="utf-8")  # 导出失败清单
                self._log(f"失败清单已导出: {failed_file}")  # 日志提示
            self._log(f"处理完成：成功 {success}，失败 {fail}。")  # 记录最终统计
            self.status_var.set(f"完成：成功 {success}，失败 {fail}")  # 更新最终状态
            if self._stop_event.is_set():  # 如果是用户主动停止
                messagebox.showinfo("已停止", f"任务已停止。当前结果：成功 {success}，失败 {fail}")  # 弹窗提示“已停止”
            else:  # 正常全部处理完成
                messagebox.showinfo("完成", f"处理完成：成功 {success}，失败 {fail}")  # 弹窗提示“完成”
        except Exception as e:  # noqa: BLE001  # 捕获任务级异常
            self.status_var.set("处理失败")  # 状态改为失败
            messagebox.showerror("错误", str(e))  # 弹出错误信息
        finally:
            self._running = False  # 任务结束，清除运行标记
            if self._start_btn:  # 如果开始按钮存在
                self._start_btn.configure(state="normal")  # 重新启用开始按钮
            if self._pause_btn:  # 如果暂停按钮存在
                self._pause_btn.configure(state="disabled", text="暂停")  # 禁用暂停按钮并复位文案
            if self._stop_btn:  # 如果停止按钮存在
                self._stop_btn.configure(state="disabled")  # 禁用停止按钮

    # 点击“暂停/继续”时的逻辑
    def _toggle_pause(self) -> None:
        if not self._running:  # 仅在任务运行中允许暂停/继续
            return
        if self._pause_event.is_set():  # 当前是运行状态 -> 切换到暂停
            self._pause_event.clear()  # 清除事件，后台线程 wait 会阻塞
            self.status_var.set("已暂停")  # 更新状态文本
            if self._pause_btn:  # 按钮存在时
                self._pause_btn.configure(text="继续")  # 改成“继续”
            self._log("任务已暂停。")  # 记录日志
        else:  # 当前是暂停状态 -> 切换到继续
            self._pause_event.set()  # 设置事件，后台线程继续
            if self._pause_btn:  # 按钮存在时
                self._pause_btn.configure(text="暂停")  # 改回“暂停”
            self._log("任务已继续。")  # 记录日志

    # 点击“停止”时的逻辑（安全停止）
    def _stop(self) -> None:
        if not self._running:  # 非运行中无需停止
            return
        self._stop_event.set()  # 设置停止标记
        self._pause_event.set()  # 若当前是暂停状态，先放行让循环能检查停止标记
        self.status_var.set("正在停止...")  # 更新状态
        self._log("收到停止指令，将在当前图片处理后停止。")  # 写日志说明行为

    # 从 gui_config.json 加载上次参数
    def _load_config(self) -> None:
        if not self._config_path.exists():  # 配置文件不存在则跳过
            return
        try:
            data = json.loads(self._config_path.read_text(encoding="utf-8"))  # 读取并解析 JSON
            self.mode_var.set(data.get("mode", self.mode_var.get()))  # 恢复模式
            self.input_var.set(data.get("input", self.input_var.get()))  # 恢复输入目录
            self.output_var.set(data.get("output", self.output_var.get()))  # 恢复输出目录
            self.text_var.set(data.get("text", self.text_var.get()))  # 恢复文本
            self.position_var.set(data.get("position", self.position_var.get()))  # 恢复位置
            self.opacity_var.set(str(data.get("opacity", self.opacity_var.get())))  # 恢复透明度
            self.color_var.set(data.get("color", self.color_var.get()))  # 恢复颜色
            self.x_ratio_var.set(str(data.get("x_ratio", self.x_ratio_var.get())))  # 恢复 x 比例
            self.y_ratio_var.set(str(data.get("y_ratio", self.y_ratio_var.get())))  # 恢复 y 比例
            self.w_ratio_var.set(str(data.get("w_ratio", self.w_ratio_var.get())))  # 恢复 w 比例
            self.h_ratio_var.set(str(data.get("h_ratio", self.h_ratio_var.get())))  # 恢复 h 比例
            self.dilate_var.set(str(data.get("dilate_px", self.dilate_var.get())))  # 恢复膨胀像素
            self.inpaint_var.set(str(data.get("inpaint_radius", self.inpaint_var.get())))  # 恢复修复半径
            self._refresh_state()  # 根据恢复后的模式刷新控件状态
        except Exception:
            pass  # 若配置损坏或读取失败，静默忽略并使用默认值

    # 保存当前参数到 gui_config.json
    def _save_config(self) -> None:
        data = {  # 组织要持久化的参数字典
            "mode": self.mode_var.get(),
            "input": self.input_var.get(),
            "output": self.output_var.get(),
            "text": self.text_var.get(),
            "position": self.position_var.get(),
            "opacity": self.opacity_var.get(),
            "color": self.color_var.get(),
            "x_ratio": self.x_ratio_var.get(),
            "y_ratio": self.y_ratio_var.get(),
            "w_ratio": self.w_ratio_var.get(),
            "h_ratio": self.h_ratio_var.get(),
            "dilate_px": self.dilate_var.get(),
            "inpaint_radius": self.inpaint_var.get(),
        }
        self._config_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")  # 写入 JSON

    # 解析颜色字符串（如 "255,255,255" -> (255,255,255)）
    @staticmethod
    def _parse_color(raw: str) -> tuple[int, int, int]:
        parts = [p.strip() for p in raw.split(",")]  # 按逗号切分并去空格
        if len(parts) != 3:  # 颜色分量不是 3 个则报错
            raise ValueError("颜色格式错误，应为 R,G,B")
        return tuple(max(0, min(255, int(x))) for x in parts)  # 转 int 并夹紧 0~255

    # 预览去水印区域：取第一张图画红框显示
    def _preview_remove_area(self) -> None:
        input_dir = Path(self.input_var.get().strip())  # 获取输入目录路径
        if not input_dir.exists():  # 输入目录无效
            messagebox.showerror("错误", "请先选择有效的输入目录")  # 提示用户
            return
        files = list(iter_images(input_dir))  # 收集输入目录图片
        if not files:  # 没有图片
            messagebox.showwarning("提示", "输入目录没有图片")  # 提示用户
            return

        first = files[0]  # 默认拿第一张图做预览
        try:
            cfg = RemoveWatermarkConfig(  # 根据当前界面参数构造去水印配置
                x_ratio=float(self.x_ratio_var.get()),
                y_ratio=float(self.y_ratio_var.get()),
                w_ratio=float(self.w_ratio_var.get()),
                h_ratio=float(self.h_ratio_var.get()),
                dilate_px=int(self.dilate_var.get()),
                inpaint_radius=int(self.inpaint_var.get()),
            )
            img = Image.open(first).convert("RGB")  # 打开预览图并转 RGB
            w, h = img.size  # 获取图像宽高
            x, y, ww, hh = get_remove_rect(w, h, cfg)  # 计算红框区域
            draw = ImageDraw.Draw(img)  # 创建绘图对象
            draw.rectangle([x, y, x + ww, y + hh], outline=(255, 0, 0), width=3)  # 画红色矩形框

            max_side = 680  # 预览窗口中图像最长边限制
            scale = min(max_side / w, max_side / h, 1.0)  # 计算缩放比例（不放大，只缩小）
            if scale < 1.0:  # 仅当原图过大时缩放
                img = img.resize((int(w * scale), int(h * scale)))  # 等比缩放预览图

            top = tk.Toplevel(self)  # 创建子窗口
            top.title(f"去水印区域预览 - {first.name}")  # 子窗口标题
            tk.Label(top, text="红框为去水印区域（基于当前参数）").pack(pady=6)  # 说明文案

            photo = ImageTk.PhotoImage(img)  # Pillow 图像转 Tk 可显示对象
            self._preview_image_ref = photo  # 保存引用，避免图像被回收
            lbl = tk.Label(top, image=photo)  # 创建图像显示控件
            lbl.pack(padx=8, pady=8)  # 显示图像
        except Exception as e:  # noqa: BLE001  # 预览过程异常统一捕获
            messagebox.showerror("预览失败", str(e))  # 显示错误


# GUI 入口函数
def main() -> None:
    app = WatermarkGUI()  # 创建 GUI 应用实例
    app.mainloop()  # 启动 Tk 事件循环


if __name__ == "__main__":  # 直接运行该文件时
    main()  # 启动 GUI

