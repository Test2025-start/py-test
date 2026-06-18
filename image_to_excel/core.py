import os
import re
import xlsxwriter
from PIL import Image as PILImage


# 换算系数
PX_TO_COL_WIDTH = 1.0 / 7.0   # 像素 → Excel 列宽单位
PX_TO_ROW_HEIGHT = 0.75       # 像素 → Excel 行高点单位


def _parse_start_cell(start_cell):
    """
    解析起始单元格编码（如 'A1', 'ABC19'）。
    返回 (col_prefix, row_num)，例如 ('A', 1), ('ABC', 19)。
    若解析失败返回 None。
    """
    m = re.match(r'^([A-Za-z]+)(\d+)$', str(start_cell).strip())
    if not m:
        return None
    return m.group(1).upper(), int(m.group(2))


def _make_cell_label(col_prefix, row_num):
    """生成单元格标签，如 A1, ABC20"""
    return f"{col_prefix}{row_num}"


def _import_images(
    ws, image_files, image_dir, display_w, display_h,
    columns, spacing_x, spacing_y, progress_callback,
    start_sequence="A1", seq_format=None,
    label_position="above",
    spacer_cols=1, spacer_rows=1,
):
    """
    使用 insert_image() 精确控制图片位置和尺寸，图片完全填满单元格。
    object_positioning=1 使图片随单元格移动和缩放。

    参数:
        spacing_x > 0 时按 spacer_cols 列空白间隔（默认1列）
        spacing_y > 0 时按 spacer_rows 行空白间隔（默认1行）
        label_position: 'above'=编号在图片上方(默认), 'below'=编号在图片下方
    """
    total = len(image_files)
    img_row = 0
    img_col = 0

    parsed = _parse_start_cell(start_sequence)
    if not all(parsed):
        raise ValueError(f"起始编码格式无效: '{start_sequence}'，应为如 A1、ABC19 格式")
    col_prefix, base_row = parsed

    # 每个图片块占用行数：序号行 + 图片行 + 间距行*N
    sc = spacer_cols if spacing_x > 0 else 0
    sr = spacer_rows if spacing_y > 0 else 0
    ROWS_PER_BLOCK = 2 + sr   # 序号+图片+间距N行
    COLS_PER_IMAGE = 1 + sc   # 图片+N列间隔

    for idx, filename in enumerate(image_files):
        image_path = os.path.abspath(os.path.join(image_dir, filename))

        try:
            with PILImage.open(image_path) as pil_img:
                orig_w, orig_h = pil_img.size

            dw = display_w if display_w is not None else orig_w
            dh = display_h if display_h is not None else orig_h

            # ── 列位置 ─────────────────────────────────
            excel_col = img_col * COLS_PER_IMAGE

            # ── 行位置 ────────────────────────────────
            block_start = img_row * ROWS_PER_BLOCK

            # 根据位置决定序号行和图片行的偏移
            if label_position == "below":
                excel_row = block_start          # 图片在上面
                seq_row = block_start + 1         # 编号在下面
            else:  # above
                seq_row = block_start             # 编号在上面
                excel_row = block_start + 1       # 图片在下面

            # ── 图片单元格尺寸 ─────────────────────────
            ws.set_column(excel_col, excel_col, dw * PX_TO_COL_WIDTH)
            ws.set_row(excel_row, dh * PX_TO_ROW_HEIGHT)

            # ── 间距列 ────────────────────────────────
            if sc > 0 and img_col < columns - 1:
                for i in range(1, sc + 1):
                    spc_c = excel_col + i
                    ws.set_column(spc_c, spc_c,
                                  spacing_x / sc * PX_TO_COL_WIDTH)

            # ── 间距行 ────────────────────────────────
            if sr > 0:
                base_spacer = block_start + 2  # 在序号+图片之后
                for i in range(sr):
                    sp_r = base_spacer + i
                    ws.set_row(sp_r, spacing_y / sr * PX_TO_ROW_HEIGHT)

            # ── 写入序号（单元格编码） ─────────────────
            cell_label = _make_cell_label(col_prefix, base_row + idx)
            ws.write(seq_row, excel_col, cell_label, seq_format)

            # ── 插入图片（精确像素定位，完全填满单元格） ──
            # insert_image 比 embed_image 更可控：可指定偏移+宽高
            ws.insert_image(excel_row, excel_col, image_path, {
                'x_offset': 0,        # 左边距=0
                'y_offset': 0,        # 上边距=0
                'width': dw,          # 宽度=单元格宽度
                'height': dh,         # 高度=单元格高度
                'object_positioning': 1,  # 随单元格移动和缩放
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
    start_sequence="A1",
    label_position="above",
    spacer_cols=1,
    spacer_rows=1,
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
        start_sequence:    起始单元格编码，如 'A1'->A1,A2... 或 'ABC19'->ABC19,ABC20... (默认 A1)
        label_position:    编号位置 'above'=图片上方(默认), 'below'=图片下方
        spacer_cols:       间隔列数，默认 1（spacing_x>0时生效）
        spacer_rows:       间隔行数，默认 1（spacing_y>0时生效）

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

    # ── 序号格式 ─────────────────────────────────────────
    seq_format = wb.add_format({
        'align': 'center',
        'valign': 'vcenter',
        'bold': True,
        'font_size': 11,
    })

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

    # ── 导入图片（insert_image 精确像素定位填满单元格） ────
    image_count = _import_images(
        ws, image_files, image_dir, display_w, display_h,
        columns, spacing_x, spacing_y, progress_callback,
        start_sequence=start_sequence, seq_format=seq_format,
        label_position=label_position,
        spacer_cols=spacer_cols, spacer_rows=spacer_rows,
    )

    wb.close()
    print(f"[完成] 成功导入 {image_count} 张图片到 {output_excel}")
    return True
