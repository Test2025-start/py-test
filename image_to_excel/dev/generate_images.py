"""开发用脚本：本地生成测试图片到 image_to_excel/test_images。"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

_PKG_ROOT = Path(__file__).resolve().parents[1]
generate_dir = _PKG_ROOT / "test_images"
generate_dir.mkdir(parents=True, exist_ok=True)

num_images = 2000

for i in range(1, num_images + 1):
    try:
        img = Image.new(
            "RGB",
            (200, 200),
            color=(
                random.randint(0, 255),
                random.randint(0, 255),
                random.randint(0, 255),
            ),
        )

        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.load_default()
            draw.text((10, 10), f"Image {i}", fill=(255, 255, 255), font=font)
        except Exception:
            draw.text((10, 10), f"Image {i}", fill=(255, 255, 255))

        file_path = generate_dir / f"image_{i}.jpg"
        img.save(file_path)

        if i % 100 == 0:
            print(f"已生成 {i}/{num_images} 张图片")
    except Exception as e:
        print(f"生成第 {i} 张图片时出错: {e}")

print(f"生成完成，共生成 {num_images} 张图片到 {generate_dir} 目录")
