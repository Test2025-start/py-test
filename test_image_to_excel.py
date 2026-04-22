import os
from image_to_excel.core import import_images_to_excel

# 测试参数
image_dir = "D:/oneDrive/Desktop/img_test"
output_excel = "D:/oneDrive/Desktop/img_test/test.xlsx"
image_width = 100
image_height = 100

print(f"测试图片导入功能...")
print(f"图片目录: {image_dir}")
print(f"输出Excel: {output_excel}")
print(f"图片尺寸: {image_width}x{image_height}")

# 检查目录是否存在
if not os.path.exists(image_dir):
    print(f"错误: 图片目录 {image_dir} 不存在")
else:
    # 检查目录中的图片文件
    image_files = [f for f in os.listdir(image_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]
    print(f"找到 {len(image_files)} 个图片文件")
    
    if len(image_files) > 0:
        print("开始导入图片...")
        try:
            success = import_images_to_excel(image_dir, output_excel, image_width, image_height)
            if success:
                print(f"成功: 图片已导入到 {output_excel}")
            else:
                print("失败: 导入过程中出现错误")
        except Exception as e:
            print(f"错误: {e}")
    else:
        print("错误: 图片目录中没有图片文件")