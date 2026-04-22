from PIL import Image, ImageDraw, ImageFont
import os
import random

# 生成目录
generate_dir = r"image_to_excel\test_images"

# 确保目录存在
if not os.path.exists(generate_dir):
    os.makedirs(generate_dir)

# 生成2000张图片
num_images = 2000

for i in range(1, num_images + 1):
    try:
        # 创建一个200x200的图片
        img = Image.new('RGB', (200, 200), color=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
        
        # 在图片上绘制文字
        draw = ImageDraw.Draw(img)
        # 尝试使用默认字体
        try:
            font = ImageFont.load_default()
            draw.text((10, 10), f"Image {i}", fill=(255, 255, 255), font=font)
        except:
            draw.text((10, 10), f"Image {i}", fill=(255, 255, 255))
        
        # 保存图片
        file_path = os.path.join(generate_dir, f"image_{i}.jpg")
        img.save(file_path)
        
        # 每生成100张图片显示进度
        if i % 100 == 0:
            print(f"已生成 {i}/{num_images} 张图片")
    except Exception as e:
        print(f"生成第 {i} 张图片时出错: {e}")

print(f"生成完成，共生成 {num_images} 张图片到 {generate_dir} 目录")