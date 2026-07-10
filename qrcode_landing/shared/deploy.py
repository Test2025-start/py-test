"""共享部署模块 — Git 推送到 GitHub Pages

提供可复用的部署逻辑，供 admin/app.py 和 CLI 工具调用。

增量部署模式：
- 克隆现有 gh-pages 分支到临时目录
- 只替换需要更新的文件（config.js、admin/、assets/）
- 保留其他所有文件（CNAME、README、其他协作者的图片等）
- 使用普通 git push（非 force），保留远程历史
"""
import logging
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger("deploy")


def deploy_to_github(
    output_dir: str | Path,
    repo_url: str,
    token: str,
    branch: str = "gh-pages",
    subdir: str = "",
    commit_message: str = "Deploy: site update",
) -> tuple[bool, str, str]:
    """
    增量部署到 GitHub Pages。

    无论是否指定 subdir，都使用增量更新模式：
    1. 克隆现有 gh-pages 分支到临时目录
    2. 只替换需要更新的文件
    3. 保留其他所有文件（其他协作者的图片、CNAME 等）
    4. 使用普通 git push（非 force），保留远程历史

    Args:
        output_dir: 生成站点的本地目录
        repo_url: GitHub 仓库 URL
        token: GitHub Personal Access Token
        branch: 推送目标分支，默认 gh-pages
        subdir: 子目录（可选，如 site-dev）
        commit_message: 提交信息

    Returns:
        (成功, 消息, 访问URL)
    """
    output_path = Path(output_dir)

    if not output_path.exists():
        return False, f"输出目录不存在: {output_dir}", ""

    if not repo_url or not token:
        return False, "请先配置 GitHub 仓库 URL 和 Token", ""

    # 拼接带 token 的 URL
    if token and repo_url.startswith("https://"):
        remote_url = repo_url.replace("https://", f"https://{token}@")
    else:
        remote_url = repo_url

    def _run(args: list[str], cwd: str) -> tuple[int, str, str]:
        r = subprocess.run(["git"] + args, cwd=cwd,
                           capture_output=True, text=True)
        return r.returncode, r.stdout.strip(), r.stderr.strip()

    # === 增量部署模式：克隆 → 替换 → 推送 ===
    tmpdir = tempfile.mkdtemp(prefix="ghpages_deploy_")
    changed_files = []
    try:
        # 1. 克隆现有 gh-pages 分支
        logger.info("克隆现有 %s 分支...", branch)
        code, _, err = _run(
            ["clone", "--depth", "1", "--branch", branch,
             remote_url, tmpdir], cwd=str(Path(tmpdir).parent))
        if code != 0:
            # 分支不存在，用 git init 新建
            logger.info("%s 分支不存在，创建新分支", branch)
            code, _, err = _run(["init"], tmpdir)
            if code != 0:
                return False, f"git init 失败: {err}", ""
            _run(["remote", "add", "origin", remote_url], tmpdir)
            _run(["checkout", "-b", branch], tmpdir)
        else:
            _run(["remote", "set-url", "origin", remote_url], tmpdir)

        # 2. 确定目标目录
        if subdir:
            target_dir = Path(tmpdir) / subdir
        else:
            target_dir = Path(tmpdir)

        # 3. 增量更新：只替换需要更新的文件/目录
        # 要更新的目录列表
        update_dirs = ["assets", "admin"]
        # 要更新的文件列表
        update_files = ["config.js", "config.live.js", "index.html"]

        # 复制目录
        for dir_name in update_dirs:
            src = output_path / dir_name
            if src.exists():
                dst = target_dir / dir_name
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst, dirs_exist_ok=True)
                changed_files.append(f"{dir_name}/")
                logger.info("已更新目录: %s/", dir_name)

        # 复制文件
        for file_name in update_files:
            src = output_path / file_name
            if src.exists():
                dst = target_dir / file_name
                shutil.copy2(src, dst)
                changed_files.append(file_name)
                logger.info("已更新文件: %s", file_name)

        # 复制其他非目录文件（如 CNAME、favicon 等）
        for item in output_path.iterdir():
            if item.name in (".git",) or item.name in update_dirs or item.name in update_files:
                continue
            dest = target_dir / item.name
            if item.is_dir():
                shutil.copytree(item, dest, dirs_exist_ok=True)
                changed_files.append(f"{item.name}/")
            else:
                shutil.copy2(item, dest)
                changed_files.append(item.name)

        logger.info("增量更新完成，变更 %d 个项目", len(changed_files))

        # 4. 提交并推送（普通 push，不用 force）
        _run(["add", "-A"], tmpdir)
        code, _, err = _run(["commit", "-m", commit_message, "--allow-empty"],
                            tmpdir)
        if code not in (0, 1):
            return False, f"提交失败: {err}", ""

        code, _, err = _run(["push", "origin", branch], tmpdir)
        if code != 0:
            if "rejected" in err.lower() or "non-fast-forward" in err.lower():
                logger.info("检测到远端更新，先拉取合并...")
                # 浅克隆无法 rebase（无共同历史），先 unshallow
                _run(["fetch", "--unshallow", "origin"], tmpdir)
                rc, _, perr = _run(["pull", "--rebase", "origin", branch], tmpdir)
                if rc != 0:
                    return False, f"远端有冲突，rebase 失败（不自动强推）：{perr}", ""
                code, _, err = _run(["push", "origin", branch], tmpdir)
                if code != 0:
                    return False, f"推送失败(合并后): {err}", ""
            elif "Authentication" in err or "403" in err:
                return False, "认证失败，请检查 GitHub Token", ""
            else:
                return False, f"推送失败: {err}", ""

        deploy_url = _get_github_pages_url(repo_url, subdir)
        logger.info("增量部署成功: %s", deploy_url)
        return True, "部署成功（增量更新，已保留其他文件）", deploy_url

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    return False, "未知错误", ""


def get_changed_files_summary(output_dir: str | Path, subdir: str = "") -> list[str]:
    """
    获取将要变更的文件列表（用于部署前预览）

    Returns:
        变更的文件/目录名列表
    """
    output_path = Path(output_dir)
    if not output_path.exists():
        return []

    changed = []
    update_dirs = ["assets", "admin"]
    update_files = ["config.js", "config.live.js", "index.html"]

    for dir_name in update_dirs:
        if (output_path / dir_name).exists():
            changed.append(f"{dir_name}/")

    for file_name in update_files:
        if (output_path / file_name).exists():
            changed.append(file_name)

    # 其他文件
    for item in output_path.iterdir():
        if item.name not in (".git",) and item.name not in update_dirs and item.name not in update_files:
            changed.append(item.name + ("/" if item.is_dir() else ""))

    return changed


def _get_github_pages_url(repo_url: str, subdir: str = "") -> str:
    """根据仓库 URL 和子目录推导 GitHub Pages 访问 URL"""
    m = re.match(r'https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?$', repo_url)
    if m:
        user = m.group(1)
        repo = m.group(2)
        url = f"https://{user}.github.io/{repo}/"
        if subdir:
            url += f"{subdir}/"
        return url
    return ""


# 项目根目录 (py-test/)
PROJECT_ROOT = Path(__file__).parent.parent.parent


def get_output_dir(env: str = "dev") -> Path:
    """获取分环境的输出目录（路径从环境注册表读取）。"""
    from shared.env_registry import get_env
    env_entry = get_env(env)
    return PROJECT_ROOT / env_entry["output_dir"]


# ============ 部署护栏入口 ============

import json
import urllib.request

_DATA_DIR = Path(__file__).parent.parent / "admin" / "_data"
_DEPLOY_CONFIG_DIR = _DATA_DIR / "deploy"


def load_deploy_config(env: str) -> dict:
    """读取指定环境的部署配置（含解密 token）。

    注册表是 repo_url/branch 的权威来源，覆盖部署配置中的值（防漂移）。
    """
    from shared.env_registry import get_env
    env_entry = get_env(env)
    dc_path = _DEPLOY_CONFIG_DIR / env_entry["deploy_config_file"]
    if not dc_path.exists():
        return {"repo_url": env_entry["repo_url"], "branch": env_entry["branch"],
                "token": "", "subdir": ""}
    raw = json.loads(dc_path.read_text(encoding="utf-8"))
    raw["token"] = _decrypt_token(raw.get("token", ""))
    raw["repo_url"] = env_entry["repo_url"]  # 注册表权威，防漂移
    raw["branch"] = env_entry["branch"]
    return raw


def _decrypt_token(token: str) -> str:
    """解密 token，兼容 PLAIN: 前缀与 Fernet 加密。"""
    if not token:
        return ""
    if token.startswith("PLAIN:"):
        return token[6:]
    try:
        from cryptography.fernet import Fernet
        key_file = _DATA_DIR / ".encryption_key"
        if not key_file.exists():
            return ""
        return Fernet(key_file.read_bytes()).decrypt(token.encode()).decode()
    except Exception:
        return ""


def _fetch_remote_config(site_url: str) -> dict | None:
    """拉取线上 config.live.js 并解析为 dict。失败返回 None。"""
    if not site_url:
        return None
    url = site_url.rstrip("/") + "/config.live.js"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "qrcode-landing-deploy"})
        with urllib.request.urlopen(req, timeout=15) as r:
            text = r.read().decode("utf-8")
        m = re.search(r"SITE_CONFIG\s*=\s*([\s\S]*?);\s*$", text)
        if not m:
            return None
        return json.loads(m.group(1))
    except Exception as e:
        logger.warning("拉取远程 config.live.js 失败：%s (%s)", url, e)
        return None


def _config_diff_summary(local: dict, remote: dict | None) -> str:
    """对比本地 config 与远程 config.live.js，返回差异摘要。"""
    if remote is None:
        return "无法获取远程配置（首次部署或网络问题），跳过 diff"
    diffs = []
    lb = local.get("brand", {}).get("name")
    rb = remote.get("brand", {}).get("name")
    if lb != rb:
        diffs.append(f"品牌: {rb} -> {lb}")
    lp = len(local.get("products", []))
    rp = len(remote.get("products", []))
    if lp != rp:
        diffs.append(f"产品数: {rp} -> {lp}")
    lc = local.get("contact", {})
    rc = remote.get("contact", {})
    for ch in ("wechat", "whatsapp", "website"):
        if lc.get(ch, {}).get("enabled") != rc.get(ch, {}).get("enabled"):
            diffs.append(f"联系-{ch}: 开关变化")
    if not diffs:
        return "无配置差异（仅代码/资源变更）"
    return "；".join(diffs)


def deploy(env: str, *, confirm: bool = False, output_dir: str | Path | None = None) -> tuple[bool, str]:
    """带护栏的部署入口（Flask/CLI 路径）。

    护栏：目标展示 -> 部署前 diff -> PROD 确认门 -> 非强推推送 -> 部署后校验。
    PROD 必须 confirm=True（CLI 经交互确认后传入；脚本不可自动绕过）。
    output_dir 为 None 时从注册表取；否则用调用方提供的生成目录。
    """
    from shared.env_registry import get_env

    env_entry = get_env(env)
    dc = load_deploy_config(env)
    src_dir = Path(output_dir) if output_dir else get_output_dir(env)
    site_url = env_entry.get("site_url", "")

    # 1. 目标展示
    target_msg = (f"目标环境: {env} | 仓库: {env_entry['repo_url']} | "
                  f"分支: {env_entry['branch']} | 线上: {site_url} | 本地: {src_dir}")
    logger.info("部署目标: %s", target_msg)

    if not dc.get("token"):
        return False, f"未配置 {env} 的 GitHub Token，请在管理后台填入后重试"

    if not src_dir.exists():
        return False, f"输出目录不存在: {src_dir}（请先生成站点）"

    # 2. 部署前 diff（本地 config vs 远程 config.live.js）
    local_config_path = _DATA_DIR / env_entry["config_file"]
    local_config = json.loads(local_config_path.read_text(encoding="utf-8")) if local_config_path.exists() else {}
    remote_config = _fetch_remote_config(site_url)
    diff_msg = _config_diff_summary(local_config, remote_config)
    logger.info("配置 diff: %s", diff_msg)

    # 3. PROD 确认门
    if env == "prod" and not confirm:
        return False, "PROD 部署需显式确认（confirm=True）。CLI 交互确认；脚本不可自动绕过。"

    # 4. 推送（deploy_to_github 已是非强推 + rebase-on-fork）
    ok, msg, url = deploy_to_github(
        output_dir=src_dir,
        repo_url=env_entry["repo_url"],
        token=dc["token"],
        branch=env_entry["branch"],
        subdir=dc.get("subdir", ""),
        commit_message=f"Deploy: {env} site update",
    )
    if not ok:
        return False, f"推送失败: {msg}"

    # 5. 部署后校验：回拉远程 config.live.js 比对
    if site_url and local_config:
        import time
        time.sleep(2)  # 等 GitHub Pages 反映
        verified = _fetch_remote_config(site_url)
        if verified is None:
            return True, f"部署成功，但线上校验拉取失败（可能 CDN 延迟）：{site_url} | diff: {diff_msg}"
        vbrand = verified.get("brand", {}).get("name")
        lbrand = local_config.get("brand", {}).get("name")
        if vbrand != lbrand:
            return True, (f"部署成功，但线上品牌字段不符（线上={vbrand}，预期={lbrand}），"
                          f"可能 CDN 缓存；diff: {diff_msg}")
    logger.info("部署后校验通过")
    return True, f"部署成功: {site_url} | diff: {diff_msg}"


def _cli_main():
    """CLI 入口：python -m shared.deploy --env prod（PROD 交互确认，无 --yes）。"""
    import sys
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    import argparse
    parser = argparse.ArgumentParser(description="带护栏的部署入口")
    parser.add_argument("--env", required=True, choices=["dev", "prod"])
    args = parser.parse_args()

    confirm = False
    if args.env == "prod":
        from shared.env_registry import get_env
        e = get_env("prod")
        print("=" * 50)
        print("⚠️  即将部署到 PROD（生产环境）")
        print("=" * 50)
        print(f"仓库: {e['repo_url']}")
        print(f"分支: {e['branch']}")
        print(f"线上: {e.get('site_url', '')}")
        print()
        ans = input("确认部署到 PROD？输入 yes 继续，其他取消: ").strip().lower()
        if ans != "yes":
            print("已取消")
            return
        confirm = True

    ok, msg = deploy(args.env, confirm=confirm)
    print(("✅ " if ok else "❌ ") + msg)


if __name__ == "__main__":
    _cli_main()
