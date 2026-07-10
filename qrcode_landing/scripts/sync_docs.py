"""架构文档单一真源同步 + drift 检测。

规范源：qrcode_landing/ARCHITECTURE.md、qrcode_landing/PROJECT_BLUEPRINT.md
目标 skill 目录：.claude / .codebuddy / .cursor / .trae 下的 skills/qrcode-landing/

用法：
  python scripts/sync_docs.py            # 同步规范源到各 skill 目录
  python scripts/sync_docs.py --check    # 仅检测漂移（含 deploy_config vs registry），漂移则非零退出
"""
import json
import sys
from pathlib import Path

QL_DIR = Path(__file__).resolve().parent.parent          # qrcode_landing/
PYTEST_ROOT = QL_DIR.parent                               # py-test/
sys.path.insert(0, str(QL_DIR))

CANONICAL_DOCS = [
    QL_DIR / "ARCHITECTURE.md",
    QL_DIR / "PROJECT_BLUEPRINT.md",
]
SKILL_DIRS = [
    PYTEST_ROOT / ".claude" / "skills" / "qrcode-landing",
    PYTEST_ROOT / ".codebuddy" / "skills" / "qrcode-landing",
    PYTEST_ROOT / ".cursor" / "skills" / "qrcode-landing",
    PYTEST_ROOT / ".trae" / "skills" / "qrcode-landing",
]


def sync(check_only: bool = False) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    drift = False

    # 1. 规范源 -> 各 skill 目录
    for doc in CANONICAL_DOCS:
        if not doc.exists():
            print(f"[WARN] 规范源不存在: {doc}")
            continue
        canonical = doc.read_text(encoding="utf-8")
        for skill_dir in SKILL_DIRS:
            if not skill_dir.exists():
                continue
            target = skill_dir / doc.name
            if not target.exists():
                continue
            current = target.read_text(encoding="utf-8")
            if current != canonical:
                drift = True
                if check_only:
                    print(f"[DRIFT] {target} 与规范源不一致（需重新生成）")
                else:
                    target.write_text(canonical, encoding="utf-8")
                    print(f"[SYNC] {target} <- {doc.name}")

    # 2. deploy_config vs registry 元数据一致性（5.5）
    try:
        from shared.env_registry import load_registry
        registry = load_registry()
        deploy_dir = QL_DIR / "admin" / "_data" / "deploy"
        for env_name, entry in registry["environments"].items():
            dc_path = deploy_dir / entry["deploy_config_file"]
            if not dc_path.exists():
                continue
            dc = json.loads(dc_path.read_text(encoding="utf-8"))
            if dc.get("repo_url") and dc["repo_url"] != entry["repo_url"]:
                drift = True
                print(f"[DRIFT] {env_name} deploy_config repo_url ({dc['repo_url']}) != registry ({entry['repo_url']})")
            if dc.get("branch") and dc["branch"] != entry["branch"]:
                drift = True
                print(f"[DRIFT] {env_name} deploy_config branch ({dc['branch']}) != registry ({entry['branch']})")
    except Exception as e:
        print(f"[WARN] registry/deploy_config 一致性检查失败: {e}")

    if check_only:
        if drift:
            print("❌ 检测到漂移，请运行 python scripts/sync_docs.py 修正")
            return 1
        print("✅ 无漂移")
    else:
        print("✅ 同步完成" if not drift else "✅ 已同步（规范源已覆盖漂移的拷贝）")
    return 0


if __name__ == "__main__":
    check = "--check" in sys.argv
    sys.exit(sync(check_only=check))
