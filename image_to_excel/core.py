import os
import xlsxwriter
from PIL import Image as PILImage


# 换算系数
PX_TO_COL_WIDTH = 1.0 / 7.0   # 像素 → Excel 列宽单位
PX_TO_ROW_HEIGHT = 0.75       # 像素 → Excel 行高点单位


def _import_images(
    ws, image_files, image_dir, display_w, display_h,
    columns, spacing_x, spacing_y, progress_callback
):
    """
    使用 embed_image() 将图片真正嵌入单元格（Excel 365 Place in Cell 效果）。
    图片固定在单元格内，右键可看到「图片嵌入单元格」选项。

    spacing=0 时无间隔列/行（连续排列），spacing>0 时独立控制间距。
    """
    total = len(image_files)
    img_row = 0
    img_col = 0

    for idx, filename in enumerate(image_files):
        image_path = os.path.abspath(os.path.join(image_dir, filename))

        try:
            with PILImage.open(image_path) as pil_img:
                orig_w, orig_h = pil_img.size

            dw = display_w if display_w is not None else orig_w
            dh = display_h if display_h is not None else orig_h

            # ── 独立计算列/行位置 ──────────────────────
            if spacing_x > 0:
                excel_col = img_col * 2       # 隔列（留间距列）
            else:
                excel_col = img_col             # 连续排列

            if spacing_y > 0:
                excel_row = img_row * 2       # 隔行（留间距行）
            else:
                excel_row = img_row             # 连续排列

            # ── 图片单元格尺寸 ─────────────────────────
            ws.set_column(excel_col, excel_col, dw * PX_TO_COL_WIDTH)
            ws.set_row(excel_row, dh * PX_TO_ROW_HEIGHT)

            # ── 间距列（仅 spacing_x > 0 且非行末时）────
            if spacing_x > 0 and img_col < columns - 1:
                spacer_col = excel_col + 1
                ws.set_column(spacer_col, spacer_col,
                              spacing_x * PX_TO_COL_WIDTH)

            # ── 间距行（仅 spacing_y > 0 且行首时）──────
            if spacing_y > 0 and idx % columns == 0:
                spacer_row = excel_row + 1
                ws.set_row(spacer_row, spacing_y * PX_TO_ROW_HEIGHT)

            # ── 真正嵌入单元格 ───────────────────────
            ws.embed_image(excel_row, excel_col, image_path, {
                'description': filename,
            })

            if progress_callback:
                progress_callback(idx + 1, total, filename)

            # ── 按行优先排列 ────────────────────────────
            img_col += 1
            if img_col >= columns:
                img_col = 0
                img_row += 1

        except Exception as e:
            print(f"处理图片 {filename} 时出错: {e}")
            if progress_callback:
                progress_callback(idx + 1, total, f"{filename} [失败]")

    return total


def import_images_to_excel(
    image_dir,
    output_excel,
    image_width=None,
    image_height=None,
    columns=6,
    spacing_x=5,
    spacing_y=5,
    fit_columns_to_page=True,
    auto_orientation=True,
    progress_callback=None,
):
    """
    将目录中所有图片导入 Excel 文件（真正嵌入单元格）。

    参数:
        image_dir:       图片源目录路径
        output_excel:    输出 .xlsx 文件路径
        image_width:     图片显示宽度(像素)，None=使用原图宽度
        image_height:    图片显示高度(像素)，None=使用原图高度
        columns:         每行图片列数，默认 6
        spacing_x:       图片水平间距(像素)，默认 5（0=无间隔）
        spacing_y:       图片垂直间距(像素)，默认 5（0=无间隔）
        fit_columns_to_page: True=打印/导出PDF时强制所有列适应一页宽度
        auto_orientation:  True=根据总宽度自动选择横向/纵向纸张
        progress_callback: 可选回调 fn(current, total, filename)

    返回:
        成功返回 True，失败返回 False
    """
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

    first_path = os.path.abspath(os.path.join(image_dir, image_files[0]))
    with PILImage.open(first_path) as pil_img:
        default_w, default_h = pil_img.size

    display_w = image_width if image_width is not None else default_w
    display_h = image_height if image_height is not None else default_h

    wb = xlsxwriter.Workbook(output_excel)
    ws = wb.add_worksheet("Images")

    # ── 打印/PDF 页面设置 ────────────────────────────────
    PORTRAIT_THRESHOLD_PX = 700
    total_width_px = columns * (display_w + spacing_x)

    if auto_orientation:
        if total_width_px > PORTRAIT_THRESHOLD_PX:
            ws.set_landscape()
        else:
            ws.set_portrait()

    if fit_columns_to_page:
        ws.fit_to_pages(1, 0)

    # ── 导入图片（embed_image 真正嵌入单元格） ──────────
    image_count = _import_images(
        ws, image_files, image_dir, display_w, display_h,
        columns, spacing_x, spacing_y, progress_callback,
    )

    wb.close()
    print(f"[完成] 成功导入 {image_count} 张图片到 {output_excel}")
    return True
