"""一键生成DEV环境网站"""
import sys
import io
import json
from pathlib import Path

# 强制UTF-8输出
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 设置路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from configurator import core

# 加载DEV配置
config_path = Path(__file__).parent.parent / "admin" / "_data" / "current_config_dev.json"
with open(config_path, "r", encoding="utf-8") as f:
    config = json.load(f)

# 输出到 output_dev
output_dir = Path(__file__).parent.parent.parent / "output_dev"

print("=" * 60)
print("  LUXE Jewelry -- DEV Site Generator")
print("=" * 60)
print(f"  Brand: {config['brand']['name']['en']}")
print(f"  Products: {len(config['products'])}")
print(f"  Output: {output_dir}")
print()

success, errors, warnings = core.generate_site(config, output_dir)

if warnings:
    print(f"  WARN ({len(warnings)}):")
    for w in warnings:
        print(f"    - {w}")

if success:
    print(f"\n  [OK] Site generated successfully!")
    print(f"  Output: {output_dir}")
    print(f"  Preview: {output_dir}/index.html")
else:
    print(f"\n  [ERROR] Generation failed ({len(errors)}):")
    for e in errors:
        print(f"    - {e}")

print("\n" + "=" * 60)
