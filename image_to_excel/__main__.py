"""
ImageToExcel — 图片批量导入 Excel 工具

用法:
    # GUI 模式（无参数）
    python -m image_to_excel

    # CLI 模式（传入图片目录和输出路径）
    python -m image_to_excel <图片目录> <输出Excel> [参数]

CLI 参数:
    <图片目录>              包含图片的目录路径
    <输出Excel>            输出 .xlsx 文件路径

可选参数:
    -c, --columns N        每行图片列数 (默认: 6)
    -sx, --spacing-x N     图片水平间距/像素 (默认: 5)
    -sy, --spacing-y N     图片垂直间距/像素 (默认: 5)
    -w, --width N          图片显示宽度/像素 (默认: 原图宽度)
    -ht, --height N        图片显示高度/像素 (默认: 原图高度)
    --compatible           兼容模式(默认): 兼容 WPS/旧版Excel/PDF导出
    --embedded             嵌入模式: Excel 365 Place in Cell (WPS不兼容)

示例:
    python -m image_to_excel ./photos ./output.xlsx
    python -m image_to_excel ./photos ./output.xlsx -c 4 -sx 10 -sy 10
    python -m image_to_excel ./photos ./output.xlsx --columns 8 --width 200 --height 200
"""

import sys
import os


def run_cli():
    import argparse

    parser = argparse.ArgumentParser(
        description="图片批量导入 Excel — 将目录内图片以嵌入单元格方式导入 Excel 文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python -m image_to_excel ./photos ./output.xlsx
  python -m image_to_excel ./photos ./output.xlsx -c 4 -sx 10 -sy 10
  python -m image_to_excel ./photos ./output.xlsx --columns 8 --width 200 --height 200
        """,
    )

    parser.add_argument(
        "image_dir",
        help="图片源目录路径",
    )
    parser.add_argument(
        "output_excel",
        help="输出 .xlsx 文件路径",
    )
    parser.add_argument(
        "-c", "--columns",
        type=int, default=6,
        help="每行图片列数 (默认: 6)",
    )
    parser.add_argument(
        "-sx", "--spacing-x",
        type=int, default=5,
        help="图片水平间距/像素 (默认: 5)",
    )
    parser.add_argument(
        "-sy", "--spacing-y",
        type=int, default=5,
        help="图片垂直间距/像素 (默认: 5)",
    )
    parser.add_argument(
        "-w", "--width",
        type=int, default=None,
        help="图片显示宽度/像素 (默认: 原图宽度)",
    )
    parser.add_argument(
        "-ht", "--height",
        type=int, default=None,
        help="图片显示高度/像素 (默认: 原图高度)",
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--compatible",
        action="store_true", dest="compatible_mode", default=True,
        help="兼容模式(默认): 兼容 WPS / 旧版 Excel / PDF 导出",
    )
    mode_group.add_argument(
        "--embedded",
        action="store_false", dest="compatible_mode",
        help="嵌入模式: Excel 365 Place in Cell (WPS 不兼容)",
    )

    args = parser.parse_args()

    # 验证图片目录
    if not os.path.isdir(args.image_dir):
        print(f"错误: 目录不存在 — {args.image_dir}")
        sys.exit(1)

    from image_to_excel.core import import_images_to_excel

    print(f"图片目录: {args.image_dir}")
    print(f"输出文件: {args.output_excel}")
    mode_name = "兼容模式" if args.compatible_mode else "嵌入模式 (Place in Cell)"
    print(f"列数: {args.columns} | 水平间距: {args.spacing_x}px | 垂直间距: {args.spacing_y}px")
    print(f"模式: {mode_name}")
    if args.width:
        print(f"显示宽度: {args.width}px | 显示高度: {args.height if args.height else '原图'}")
    print()

    success = import_images_to_excel(
        image_dir=args.image_dir,
        output_excel=args.output_excel,
        image_width=args.width,
        image_height=args.height,
        columns=args.columns,
        spacing_x=args.spacing_x,
        spacing_y=args.spacing_y,
        compatible_mode=args.compatible_mode,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    # 如果传入了参数（除脚本名外），使用 CLI 模式；否则启动 GUI
    if len(sys.argv) > 1:
        run_cli()
    else:
        from gui import main
        main()
