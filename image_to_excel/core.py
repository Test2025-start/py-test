import os
import xlsxwriter
from PIL import Image as PILImage


def import_images_to_excel(
    image_dir,
    output_excel,
    image_width=None,
    image_height=None,
    columns=6,
    spacing_x=5,
    spacing_y=5,
    progress_callback=None,
):
    """
    将目录中所有图片以「嵌入单元格」方式导入 Excel 文件。

    使用 XlsxWriter 的 embed_image() 方法，通过 Excel 的 richData
    机制实现真正的「嵌入单元格」(Place in Cell)，图片不再悬浮。

    参数:
        image_dir:       图片源目录路径
        output_excel:    输出 .xlsx 文件路径
        image_width:     图片显示宽度(像素)，None=使用原图宽度
        image_height:    图片显示高度(像素)，None=使用原图高度
        columns:         每行图片列数，默认 6
        spacing_x:       图片水平间距(像素)，默认 5
        spacing_y:       图片垂直间距(像素)，默认 5
        progress_callback: 可选回调 fn(current, total, filename)

    返回:
        成功返回 True，失败返回 False
    """
    # 收集并排序图片文件
    image_extensions = (
        '.png', '.jpg', '.jpeg', '.gif', '.bmp',
        '.tiff', '.tif', '.webp',
    )
    image_files = sorted([
        f for f in os.listdir(image_dir)
        if f.lower().endswith(image_extensions)
    ])

    if not image_files:
        print(f"警告: 在 {image_dir} 中没有找到图片文件")
        return False

    total = len(image_files)

    # 先用 PIL 读取第一张图片获取默认显示尺寸
    first_path = os.path.abspath(os.path.join(image_dir, image_files[0]))
    with PILImage.open(first_path) as pil_img:
        default_w, default_h = pil_img.size

    display_w = image_width if image_width is not None else default_w
    display_h = image_height if image_height is not None else default_h

    # ── 列宽/行高换算系数 ──────────────────────────────────
    # Excel 列宽单位 ≈ 像素 / 7
    # Excel 行高单位 (点) ≈ 像素 * 0.75
    img_col_width = display_w / 7.0
    img_row_height = display_h * 0.75
    spacer_col_width = spacing_x / 7.0 if spacing_x > 0 else 0
    spacer_row_height = spacing_y * 0.75 if spacing_y > 0 else 0

    # ── 创建工作簿 ─────────────────────────────────────────
    wb = xlsxwriter.Workbook(output_excel)
    ws = wb.add_worksheet("Images")

    # ── 遍历图片并嵌入 ────────────────────────────────────
    img_row = 0  # 图片网格行 (0-based)
    img_col = 0  # 图片网格列 (0-based)

    for idx, filename in enumerate(image_files):
        image_path = os.path.abspath(os.path.join(image_dir, filename))

        try:
            # ── 读取原始尺寸（不压缩）─────────────────────────
            with PILImage.open(image_path) as pil_img:
                orig_w, orig_h = pil_img.size

            # 当前图片的显示尺寸
            dw = image_width if image_width is not None else orig_w
            dh = image_height if image_height is not None else orig_h

            # ── 计算 Excel 行列索引（含间距列/行）────────────
            excel_col = img_col * 2       # 偶数：图片列
            excel_row = img_row * 2       # 偶数：图片行

            # ── 设置图片单元格宽高 ───────────────────────────
            ws.set_column(excel_col, excel_col, dw / 7.0)
            ws.set_row(excel_row, dh * 0.75)

            # ── 设置间距列宽（每张图片右侧的间距列）──────────
            spacer_col = excel_col + 1
            if spacer_col_width > 0 and img_col < columns - 1:
                ws.set_column(spacer_col, spacer_col, spacer_col_width)

            # ── 设置间距行高 ──────────────────────────────────
            if idx % columns == 0:
                spacer_row = excel_row + 1
                if spacer_row_height > 0:
                    ws.set_row(spacer_row, spacer_row_height)

            # ── 嵌入图片到单元格（真正的 Place in Cell）──────
            ws.embed_image(excel_row, excel_col, image_path, {
                'description': filename,
            })

            if progress_callback:
                progress_callback(idx + 1, total, filename)

            # ── 按行优先排列 ──────────────────────────────────
            img_col += 1
            if img_col >= columns:
                img_col = 0
                img_row += 1

        except Exception as e:
            print(f"处理图片 {filename} 时出错: {e}")
            if progress_callback:
                progress_callback(idx + 1, total, f"{filename} [失败]")

    wb.close()
    print(f"[完成] 成功导入 {total} 张图片到 {output_excel}")
    return True
