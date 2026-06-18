import os
import re
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas


LANDSCAPE = landscape(A4)
PAGE_W, PAGE_H = LANDSCAPE

# 页边距
MARGIN_L = 2 * cm
MARGIN_R = 2 * cm
MARGIN_T = 1.5 * cm
MARGIN_B = 1.5 * cm

# 标题栏高度
TITLE_H = 1.2 * cm

# 序号标签行高（独立于图片区域）
LABEL_H = 0.55 * cm

# 图片区域内边距（0=完全填满）
IMG_MARGIN = 0


def _parse_start_cell(start_cell):
    """解析起始单元格编码（如 'A1', 'ABC19'），返回 (col_prefix, row_num)"""
    m = re.match(r'^([A-Za-z]+)(\d+)$', str(start_cell).strip())
    if not m:
        return None
    return m.group(1).upper(), int(m.group(2))


def _draw_title(c, title_text, y_top):
    """绘制红色标题栏"""
    # 红色背景
    c.setFillColorRGB(0.9, 0.1, 0.1)
    c.rect(MARGIN_L, y_top - TITLE_H,
           PAGE_W - MARGIN_L - MARGIN_R, TITLE_H,
           fill=1, stroke=0)
    # 白色文字居中
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 18)
    text_w = c.stringWidth(title_text, "Helvetica-Bold", 18)
    x = (PAGE_W - text_w) / 2
    y = y_top - TITLE_H / 2 - 6  # 微调垂直居中
    c.drawString(x, y, title_text)
    c.setFillColorRGB(0, 0, 0)  # 恢复黑色


def _draw_grid(c, images_info, start_x, start_y, cell_w, cell_h_img,
                label_position="above"):
    """
    绘制图片网格和序号标签。
    每个格子 = [标签行] + [图片行]，总高 = LABEL_H + cell_h_img
    label_position: 'above'=编号在图片上方(默认), 'below'=编号在图片下方
    """
    for info in images_info:
        col = info['col']
        row = info['row']
        x = start_x + col * cell_w
        # 每个格子的总高度（标签 + 图片）
        total_h = LABEL_H + cell_h_img
        y_top = start_y - row * total_h  # 当前格子的顶部 Y

        label = info['label']

        # ---- 计算各区域坐标 ----
        if label_position == "above":
            # 上方模式: [标签区] 在上，[图片区] 在下
            #   y_top ──── 标签区顶部
            #   │ 标签文字居中
            #   y_label_btm ──── 标签区底部 / 图片区顶部
            #   │ 图片居中
            #   y_bottom ──── 格子底部
            label_zone_top = y_top
            label_zone_btm = y_top - LABEL_H
            img_zone_top = label_zone_btm
            img_zone_btm = img_zone_top - cell_h_img
            # 标签文字垂直居中于标签区
            label_y = (label_zone_top + label_zone_btm) / 2 - 3.5  # -3.5 微调基线
            # 图片绘制区域
            draw_top = img_zone_top
            draw_bottom = img_zone_btm
        else:  # below
            # 下方模式: [图片区] 在上，[标签区] 在下
            #   y_top ──── 图片区顶部
            #   │ 图片居中
            #   img_zone_btm ──── 图片区底部 / 标签区顶部
            #   │ 标签文字居中
            #   y_bottom ──── 格子底部
            img_zone_top = y_top
            img_zone_btm = y_top - cell_h_img
            label_zone_top = img_zone_btm
            label_zone_btm = img_zone_btm - LABEL_H
            # 标签文字垂直居中于标签区
            label_y = (label_zone_top + label_zone_btm) / 2 - 3.5
            draw_top = img_zone_top
            draw_bottom = img_zone_btm

        # ---- 绘制边框线（包裹整个格子）----
        border_bottom = draw_bottom if label_position == "above" else label_zone_btm
        c.setStrokeColorRGB(0.7, 0.7, 0.7)
        c.setLineWidth(0.5)
        c.rect(x, border_bottom, cell_w, y_top - border_bottom, fill=0, stroke=1)

        # ---- 绘制编号标签 ----
        c.setFont("Helvetica-Bold", 10)
        text_w = c.stringWidth(label, "Helvetica-Bold", 10)
        label_x = x + (cell_w - text_w) / 2
        c.drawString(label_x, label_y, label)

        # ---- 绘制图片（等比例缩放、水平+垂直居中）----
        img_path = info['path']
        # 可用绘制区域（留边距）
        avail_w = cell_w - 2 * IMG_MARGIN
        avail_h = cell_h_img - 2 * IMG_MARGIN
        # 区域的左下角坐标
        img_draw_x = x + IMG_MARGIN
        img_draw_y = draw_bottom + IMG_MARGIN

        try:
            c.drawImage(img_path, img_draw_x, img_draw_y,
                        width=avail_w, height=avail_h,
                        preserveAspectRatio=True, mask='auto',
                        anchor='c')
        except Exception as e:
            print(f"[警告] PDF嵌入图片失败 {img_path}: {e}")


def generate_pdf_catalog(
    image_dir,
    output_pdf,
    columns=6,
    title="Catalog",
    start_sequence="A1",
    progress_callback=None,
    label_position="above",
):
    """
    将目录中所有图片生成网格型PDF目录。

    参数:
        image_dir:       图片源目录路径
        output_pdf:      输出 .pdf 文件路径
        columns:         每行图片列数
        title:           页面顶部红色标题
        start_sequence:  起始单元格编码，如 'A1' 或 'ABC19' (默认 A1)
        progress_callback: 可选回调 fn(current, total, filename)
        label_position:  编号位置 'above'=图片上方(默认), 'below'=图片下方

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

    parsed = _parse_start_cell(start_sequence)
    if not all(parsed):
        raise ValueError(f"起始编码格式无效: '{start_sequence}'，应为如 A1、ABC19 格式")
    col_prefix, base_row = parsed

    c = canvas.Canvas(output_pdf, pagesize=LANDSCAPE)

    # 内容区域
    content_x = MARGIN_L
    content_y = PAGE_H - MARGIN_T
    content_w = PAGE_W - MARGIN_L - MARGIN_R
    content_h = PAGE_H - MARGIN_T - MARGIN_B

    # 扣除标题栏后的可用高度
    grid_top = content_y - TITLE_H - 0.5 * cm
    grid_h = grid_top - MARGIN_B

    # 每页行数（预估，根据图片数量动态调整）
    # 先按每页固定6行计算，图片多时自动分页
    ROWS_PER_PAGE = 5

    cell_w = content_w / columns
    cell_h_total = grid_h / ROWS_PER_PAGE
    cell_h_img = cell_h_total - LABEL_H

    total = len(image_files)
    page_images = []
    current_row = 0
    current_col = 0

    for idx, filename in enumerate(image_files):
        image_path = os.path.abspath(os.path.join(image_dir, filename))

        page_images.append({
            'path': image_path,
            'label': f"{col_prefix}{base_row + idx}",
            'row': current_row,
            'col': current_col,
        })

        current_col += 1
        if current_col >= columns:
            current_col = 0
            current_row += 1

        # 一页满了，绘制并新建页面
        if current_row >= ROWS_PER_PAGE:
            _draw_title(c, title, content_y)
            _draw_grid(c, page_images, content_x, grid_top, cell_w, cell_h_img,
                       label_position=label_position)
            c.showPage()
            page_images = []
            current_row = 0
            current_col = 0

        if progress_callback:
            progress_callback(idx + 1, total, filename)

    # 绘制最后一页（如果有内容）
    if page_images:
        _draw_title(c, title, content_y)
        _draw_grid(c, page_images, content_x, grid_top, cell_w, cell_h_img,
                   label_position=label_position)
        c.showPage()

    c.save()
    print(f"[完成] 成功生成 PDF 目录: {output_pdf}")
    return True
