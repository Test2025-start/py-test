import requests
import os
import time
import random

# 下载目录
download_dir = r"image_to_excel\test_images"

# 确保目录存在
if not os.path.exists(download_dir):
    os.makedirs(download_dir)

# 下载2000张图片
num_images = 2000
success_count = 0

for i in range(1, num_images + 1):
    retries = 3
    for attempt in range(retries):
        try:
            # 使用picsum.photos API获取随机图片
            url = f"https://picsum.photos/200/200?random={i}"
            response = requests.get(url, timeout=15)
            response.raise_for_status()  # 检查HTTP响应状态
            
            # 保存图片
            file_path = os.path.join(download_dir, f"image_{i}.jpg")
            with open(file_path, "wb") as f:
                f.write(response.content)
            
            success_count += 1
            
            # 每下载100张图片显示进度
            if success_count % 100 == 0:
                print(f"已下载 {success_count}/{num_images} 张图片")
            
            # 避免请求过快被API限制，使用随机延迟
            time.sleep(0.1 + random.uniform(0, 0.2))
            break
        except Exception as e:
            print(f"下载第 {i} 张图片时出错 (尝试 {attempt+1}/{retries}): {e}")
            if attempt < retries - 1:
                time.sleep(1)  # 重试前等待1秒
            else:
                print(f"第 {i} 张图片下载失败，跳过")

print(f"下载完成，共成功下载 {success_count} 张图片到 {download_dir} 目录")