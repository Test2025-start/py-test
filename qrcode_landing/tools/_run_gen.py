"""临时生成脚本"""
import sys, io, json
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent.parent))

from configurator import core

config_path = Path(__file__).parent.parent / "admin" / "_data" / "current_config_dev.json"
with open(config_path, "r", encoding="utf-8") as f:
    config = json.load(f)

output_dir = Path(__file__).parent.parent.parent / "output_dev"

print("Generating site...")
success, errors, warnings = core.generate_site(config, output_dir)

if warnings:
    print(f"WARN ({len(warnings)}):")
    for w in warnings:
        print(f"  - {w}")

if success:
    print(f"OK! Output: {output_dir}")
else:
    print(f"ERROR ({len(errors)}):")
    for e in errors:
        print(f"  - {e}")
