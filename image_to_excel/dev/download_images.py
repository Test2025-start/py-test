"""开发用脚本：批量下载测试图片到 image_to_excel/test_images（从仓库根执行）。"""
import os
import random
import time
from pathlib import Path

import requests

_PKG_ROOT = Path(__file__).resolve().parents[1]
download_dir = _PKG_ROOT / "test_images"
download_dir.mkdir(parents=True, exist_ok=True)

num_images = 2000
success_count = 0

for i in range(1, num_images + 1):
    retries = 3
    for attempt in range(retries):
        try:
            url = f"https://picsum.photos/200/200?random={i}"
            response = requests.get(url, timeout=15)
            response.raise_for_status()

            file_path = download_dir / f"image_{i}.jpg"
            file_path.write_bytes(response.content)

            success_count += 1

            if success_count % 100 == 0:
                print(f"已下载 {success_count}/{num_images} 张图片")

            time.sleep(0.1 + random.uniform(0, 0.2))
            break
        except Exception as e:
            print(f"下载第 {i} 张图片时出错 (尝试 {attempt + 1}/{retries}): {e}")
            if attempt < retries - 1:
                time.sleep(1)
            else:
                print(f"第 {i} 张图片下载失败，跳过")

print(f"下载完成，共成功下载 {success_count} 张图片到 {download_dir} 目录")
