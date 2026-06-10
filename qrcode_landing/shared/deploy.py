"""共享部署模块 — Git 推送到 GitHub Pages

提供可复用的部署逻辑，供 admin/app.py 和 CLI 工具调用。
"""
import logging
import re
import subprocess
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
    将输出目录推送到 GitHub Pages。
    
    Args:
        output_dir: 生成站点的本地目录
        repo_url: GitHub 仓库 URL (如 https://github.com/user/repo.git)
        token: GitHub Personal Access Token
        branch: 推送目标分支，默认 gh-pages
        subdir: 子目录（DEV 环境用 site-dev）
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
    
    cwd = str(output_path)
    
    def _git(args: list[str]) -> tuple[int, str, str]:
        """执行 git 命令"""
        r = subprocess.run(
            ["git"] + args, cwd=cwd,
            capture_output=True, text=True
        )
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    
    # git init
    git_dir = output_path / ".git"
    if not git_dir.exists():
        code, _, err = _git(["init"])
        if code != 0:
            logger.error("git init 失败: %s", err)
            return False, f"git init 失败: {err}", ""
    
    # 配置远程仓库
    _git(["remote", "remove", "origin"])
    code, _, err = _git(["remote", "add", "origin", remote_url])
    if code != 0:
        logger.error("添加远程仓库失败: %s", err)
        return False, f"添加远程仓库失败: {err}", ""
    
    # add + commit + force push
    _git(["add", "-A"])
    _git(["commit", "-m", commit_message, "--allow-empty"])
    code, _, err = _git(["push", "-f", "origin", f"HEAD:{branch}"])
    
    if code != 0:
        logger.error("推送失败: %s", err)
        if "Authentication" in err or "403" in err:
            return False, "认证失败，请检查 GitHub Token", ""
        return False, f"推送失败: {err}", ""
    
    # 生成访问 URL
    deploy_url = _get_github_pages_url(repo_url, subdir)
    logger.info("部署成功: %s", deploy_url)
    return True, "部署成功", deploy_url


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
    """获取分环境的输出目录（统一在项目根目录下的 output/）"""
    if env == "dev":
        return PROJECT_ROOT / "output" / "site-dev"
    return PROJECT_ROOT / "output" / "site-prod"
