import os
from openpyxl import Workbook
from openpyxl.drawing.image import Image
from PIL import Image as PILImage

def resize_image(image_path, width, height):
    # 直接返回原始图片路径，跳过调整大小
    # 这样可以避免临时文件的问题
    return image_path

def get_column_letter(col):
    letter = ''
    while col > 0:
        col, remainder = divmod(col - 1, 26)
        letter = chr(65 + remainder) + letter
    return letter

def import_images_to_excel(image_dir, output_excel, image_width, image_height):
    wb = Workbook()
    ws = wb.active
    ws.title = "Images"
    
    row = 1
    col = 1
    
    for filename in os.listdir(image_dir):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            # 使用绝对路径
            image_path = os.path.abspath(os.path.join(image_dir, filename))
            
            try:
                # 直接使用原始图片，不调用resize_image
                img = Image(image_path)
                
                # 调整图片大小
                img.width = image_width
                img.height = image_height
                
                # 获取列字母
                col_letter = get_column_letter(col)
                
                # 设置图片嵌入单元格，而不是悬浮
                img.anchor = f"{col_letter}{row}"
                
                ws.column_dimensions[col_letter].width = image_width / 7
                ws.row_dimensions[row].height = image_height * 0.75
                
                ws.add_image(img, f"{col_letter}{row}")
                
                # 按行存储：先填充一行的所有列，然后再到下一行
                col += 1
                if col > 20:  # 每行最多20列
                    col = 1
                    row += 1
                        
            except Exception as e:
                print(f"处理图片 {filename} 时出错: {e}")
    
    # 确保输出目录存在
    output_dir = os.path.dirname(output_excel)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    wb.save(output_excel)
    return True