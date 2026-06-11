"""部署 DEV 站点到 GitHub Pages"""
import sys, io, json, os
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.deploy import deploy_to_github

# 读取部署配置
dep_config_path = Path(__file__).parent.parent / "admin" / "_data" / "deploy" / ".deploy_config_dev.json"
with open(dep_config_path, "r", encoding="utf-8") as f:
    dc = json.load(f)

token = dc["token"]
if token.startswith("PLAIN:"):
    token = token[6:]

output_dir = Path(__file__).parent.parent.parent / "output_dev"

print("=" * 60)
print("  部署 DEV 站点 → GitHub Pages")
print(f"  仓库: {dc['repo_url']}")
print(f"  分支: {dc['branch']}")
print(f"  输出: {output_dir}")
print("=" * 60)

success, msg, url = deploy_to_github(
    output_dir=output_dir,
    repo_url=dc["repo_url"],
    token=token,
    branch=dc["branch"],
    subdir=dc.get("subdir", ""),
    commit_message="Deploy: DEV site update"
)

if success:
    print(f"\n  ✅ {msg}")
    print(f"  🌐 访问: {url}")
else:
    print(f"\n  ❌ {msg}")
