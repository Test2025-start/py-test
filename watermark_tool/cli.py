from __future__ import annotations  # 延迟解析类型标注

import argparse  # 命令行参数解析标准库
from pathlib import Path  # 路径处理标准库

from watermark_tool.core import (  # 从核心模块导入配置类与处理函数
    AddWatermarkConfig,
    RemoveWatermarkConfig,
    add_watermark_to_image,
    iter_images,
    remove_watermark_from_image,
)


# 构建命令行参数解析器
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(  # 创建顶层 parser
        prog="watermark_tool",  # 程序名
        description="批量去除图片水印/批量添加图片水印",  # 帮助描述
    )
    sub = parser.add_subparsers(dest="command", required=True)  # 创建子命令容器（add/remove）

    p_add = sub.add_parser("add", help="批量添加文字水印")  # 定义 add 子命令
    p_add.add_argument("--input", required=True, help="输入目录")  # 输入目录参数
    p_add.add_argument("--output", required=True, help="输出目录")  # 输出目录参数
    p_add.add_argument("--text", required=True, help="水印文本")  # 水印文本参数
    p_add.add_argument(  # 水印位置参数
        "--position",
        default="bottom_right",
        choices=["top_left", "top_right", "bottom_left", "bottom_right", "center"],
        help="水印位置",
    )
    p_add.add_argument("--opacity", type=float, default=0.25, help="透明度 0~1")  # 透明度参数
    p_add.add_argument("--font-size-ratio", type=float, default=0.045, help="字体尺寸比例")  # 字号比例
    p_add.add_argument("--margin-ratio", type=float, default=0.03, help="边距比例")  # 边距比例
    p_add.add_argument("--color", default="255,255,255", help="RGB颜色，如 255,255,255")  # 颜色参数

    p_remove = sub.add_parser("remove", help="批量去除固定区域水印（inpaint）")  # 定义 remove 子命令
    p_remove.add_argument("--input", required=True, help="输入目录")  # 输入目录参数
    p_remove.add_argument("--output", required=True, help="输出目录")  # 输出目录参数
    p_remove.add_argument("--x-ratio", type=float, default=0.7, help="水印区域左上角X比例")  # 去水印 x 比例
    p_remove.add_argument("--y-ratio", type=float, default=0.85, help="水印区域左上角Y比例")  # 去水印 y 比例
    p_remove.add_argument("--w-ratio", type=float, default=0.28, help="水印区域宽度比例")  # 去水印宽度比例
    p_remove.add_argument("--h-ratio", type=float, default=0.12, help="水印区域高度比例")  # 去水印高度比例
    p_remove.add_argument("--dilate-px", type=int, default=6, help="掩码膨胀像素")  # 掩码膨胀
    p_remove.add_argument("--inpaint-radius", type=int, default=5, help="修复半径")  # 修复半径

    return parser  # 返回构建好的 parser


# 命令行入口主函数
def main() -> None:
    parser = build_parser()  # 创建解析器
    args = parser.parse_args()  # 解析命令行参数

    input_dir = Path(args.input).resolve()  # 规范化输入目录路径
    output_dir = Path(args.output).resolve()  # 规范化输出目录路径
    if not input_dir.exists():  # 输入目录不存在时直接报错
        raise FileNotFoundError(f"输入目录不存在: {input_dir}")

    files = list(iter_images(input_dir))  # 收集输入目录下所有图片文件
    if not files:  # 没有图片就提示并结束
        print("未找到支持的图片文件。")
        return

    print(f"共发现 {len(files)} 张图片，开始处理...")  # 打印任务总量

    success = 0  # 成功计数
    fail = 0  # 失败计数
    for src in files:  # 遍历每一张图片
        rel = src.relative_to(input_dir)  # 计算相对路径，保留目录结构
        dst = output_dir / rel  # 目标输出路径
        try:
            if args.command == "add":  # add 模式：添加水印
                color = _parse_color(args.color)  # 把颜色字符串转成 RGB 元组
                cfg = AddWatermarkConfig(  # 构造添加水印配置对象
                    text=args.text,
                    position=args.position,
                    opacity=args.opacity,
                    font_size_ratio=args.font_size_ratio,
                    margin_ratio=args.margin_ratio,
                    color=color,
                )
                add_watermark_to_image(src, dst, cfg)  # 调用核心函数处理
            else:  # remove 模式：去除水印
                cfg = RemoveWatermarkConfig(  # 构造去水印配置对象
                    x_ratio=args.x_ratio,
                    y_ratio=args.y_ratio,
                    w_ratio=args.w_ratio,
                    h_ratio=args.h_ratio,
                    dilate_px=args.dilate_px,
                    inpaint_radius=args.inpaint_radius,
                )
                remove_watermark_from_image(src, dst, cfg)  # 调用核心函数处理
            success += 1  # 当前文件处理成功，计数+1
        except Exception as e:  # noqa: BLE001  # 捕获单文件异常，不中断整体批处理
            fail += 1  # 当前文件处理失败，计数+1
            print(f"[失败] {src}: {e}")  # 打印失败文件与错误信息

    print(f"处理完成: 成功 {success}，失败 {fail}。输出目录: {output_dir}")  # 打印处理结果汇总


# 将 "255,255,255" 形式的字符串解析为 RGB 元组
def _parse_color(raw: str) -> tuple[int, int, int]:
    parts = [p.strip() for p in raw.split(",")]  # 按逗号切分并去空格
    if len(parts) != 3:  # 不是三个分量就报错
        raise ValueError("color 参数格式错误，应为 R,G,B，例如 255,255,255")
    vals = tuple(max(0, min(255, int(x))) for x in parts)  # 转整数并夹紧到 0~255
    return vals  # 返回 RGB 元组


if __name__ == "__main__":  # 当该文件被直接运行时
    main()  # 执行主函数

