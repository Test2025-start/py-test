from __future__ import annotations  # 让类型标注在运行时延迟求值，减少循环引用问题

from dataclasses import dataclass  # 使用 dataclass 简化配置类定义
from pathlib import Path  # 跨平台路径处理
from typing import Iterable  # 表示“可迭代”返回类型

import cv2  # OpenCV，用于图像修复（去水印）
import numpy as np  # 数值计算库，用于掩码矩阵处理
from PIL import Image, ImageDraw, ImageFont  # Pillow：读图、画图、字体

# 定义支持处理的图片扩展名集合
SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


@dataclass  # 添加水印参数配置类
class AddWatermarkConfig:
    text: str  # 水印文本内容
    opacity: float = 0.25  # 文本透明度（0~1）
    font_size_ratio: float = 0.045  # 字体大小占图片短边比例
    margin_ratio: float = 0.03  # 文字距离边缘的边距比例
    color: tuple[int, int, int] = (255, 255, 255)  # 文字颜色（RGB）
    position: str = "bottom_right"  # 水印位置


@dataclass  # 去水印参数配置类
class RemoveWatermarkConfig:
    x_ratio: float = 0.7  # 去水印区域左上角 X 比例
    y_ratio: float = 0.85  # 去水印区域左上角 Y 比例
    w_ratio: float = 0.28  # 去水印区域宽度比例
    h_ratio: float = 0.12  # 去水印区域高度比例
    dilate_px: int = 6  # 掩码膨胀像素
    inpaint_radius: int = 5  # 修复半径


# 把比例参数转换为实际像素矩形（x, y, w, h）
def get_remove_rect(width: int, height: int, cfg: RemoveWatermarkConfig) -> tuple[int, int, int, int]:
    x = int(width * cfg.x_ratio)  # 根据宽度计算左上角 x 像素
    y = int(height * cfg.y_ratio)  # 根据高度计算左上角 y 像素
    ww = int(width * cfg.w_ratio)  # 根据宽度计算区域宽度像素
    hh = int(height * cfg.h_ratio)  # 根据高度计算区域高度像素

    x = max(0, min(x, width - 1))  # 防止 x 越界
    y = max(0, min(y, height - 1))  # 防止 y 越界
    ww = max(1, min(ww, width - x))  # 防止宽度越界或为 0
    hh = max(1, min(hh, height - y))  # 防止高度越界或为 0
    return x, y, ww, hh  # 返回最终安全矩形


# 遍历输入目录下所有支持的图片文件
def iter_images(input_dir: Path) -> Iterable[Path]:
    for p in input_dir.rglob("*"):  # 递归遍历所有子文件/子目录
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS:  # 只保留文件且扩展名受支持
            yield p  # 逐个返回图片路径


# 对单张图片添加文字水印
def add_watermark_to_image(src: Path, dst: Path, cfg: AddWatermarkConfig) -> None:
    img = Image.open(src).convert("RGBA")  # 打开源图并转 RGBA 方便透明叠加
    w, h = img.size  # 获取图片宽高

    txt_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))  # 新建透明图层专门画文字
    draw = ImageDraw.Draw(txt_layer)  # 创建绘图对象

    font_size = max(14, int(min(w, h) * cfg.font_size_ratio))  # 按短边比例计算字体，最小 14
    font = _load_font(font_size)  # 加载字体（优先系统字体，失败则默认）

    left, top, right, bottom = draw.textbbox((0, 0), cfg.text, font=font)  # 获取文字包围盒
    tw, th = right - left, bottom - top  # 计算文字宽高
    margin = int(min(w, h) * cfg.margin_ratio)  # 计算边距像素
    x, y = _position_xy(cfg.position, w, h, tw, th, margin)  # 根据位置计算绘制坐标

    alpha = int(255 * max(0.0, min(1.0, cfg.opacity)))  # 把透明度换算成 0~255
    draw.text((x, y), cfg.text, font=font, fill=(*cfg.color, alpha))  # 在透明层画文字

    merged = Image.alpha_composite(img, txt_layer).convert("RGB")  # 透明层叠加到原图并转回 RGB
    dst.parent.mkdir(parents=True, exist_ok=True)  # 确保输出目录存在
    merged.save(dst)  # 保存处理后图片


# 对单张图片执行去水印（固定区域 + inpaint 修复）
def remove_watermark_from_image(src: Path, dst: Path, cfg: RemoveWatermarkConfig) -> None:
    bgr = cv2.imdecode(np.fromfile(str(src), dtype=np.uint8), cv2.IMREAD_COLOR)  # 兼容中文路径读取
    if bgr is None:  # 读取失败直接报错
        raise ValueError(f"无法读取图片: {src}")

    h, w = bgr.shape[:2]  # 获取图像高宽
    x, y, ww, hh = get_remove_rect(w, h, cfg)  # 计算去水印区域像素矩形

    mask = np.zeros((h, w), dtype=np.uint8)  # 创建黑色掩码（0 表示不修复）
    mask[y : y + hh, x : x + ww] = 255  # 目标区域置白（255 表示需要修复）
    if cfg.dilate_px > 0:  # 如果需要扩大修复范围
        kernel = np.ones((cfg.dilate_px, cfg.dilate_px), np.uint8)  # 创建膨胀核
        mask = cv2.dilate(mask, kernel, iterations=1)  # 掩码膨胀一次

    repaired = cv2.inpaint(bgr, mask, cfg.inpaint_radius, cv2.INPAINT_TELEA)  # 执行图像修复

    dst.parent.mkdir(parents=True, exist_ok=True)  # 确保输出目录存在
    ok, encoded = cv2.imencode(dst.suffix, repaired)  # 按目标后缀编码图片
    if not ok:  # 编码失败报错
        raise ValueError(f"保存失败: {dst}")
    encoded.tofile(str(dst))  # 兼容中文路径写文件


# 根据位置字符串计算文字左上角坐标
def _position_xy(position: str, w: int, h: int, tw: int, th: int, margin: int) -> tuple[int, int]:
    if position == "top_left":  # 左上角
        return margin, margin
    if position == "top_right":  # 右上角
        return w - tw - margin, margin
    if position == "bottom_left":  # 左下角
        return margin, h - th - margin
    if position == "center":  # 居中
        return (w - tw) // 2, (h - th) // 2
    return w - tw - margin, h - th - margin  # 默认右下角


# 按候选字体列表加载字体，保证在不同机器上尽量可用
def _load_font(font_size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "arial.ttf",  # 英文字体
        "simhei.ttf",  # 黑体
        "msyh.ttc",  # 微软雅黑
    ]
    for c in candidates:  # 依次尝试加载候选字体
        try:
            return ImageFont.truetype(c, font_size)  # 成功即返回
        except OSError:  # 当前字体不可用则继续尝试下一个
            continue
    return ImageFont.load_default()  # 全部失败则回退默认字体

