"""快速打包脚本（简化版，正式打包请用 build_onefile.bat + .spec）"""

import subprocess
import sys
from pathlib import Path


def main():
    print("QRCode 配置工具 快速打包")
    print("=" * 40)

    configurator_dir = Path(__file__).parent
    template_dir = configurator_dir.parent / "template"

    if not (template_dir / "index.html").exists():
        print("[WARN] 模板文件不存在，打包后可能缺少网站模板")
        print(f"  预期路径: {template_dir / 'index.html'}")

    add_data = ""
    if template_dir.exists():
        add_data = f' --add-data "{template_dir}{";template" if sys.platform == "win32" else ":template"}"'

    cmd = (
        f'{sys.executable} -m pyinstaller'
        f' --onefile'
        f' --windowed'
        f' --name QRCodeConfigurator'
        f' --hidden-import qrcode'
        f' --hidden-import qrcode.image.pil'
        f' --hidden-import PIL'
        f' --hidden-import PIL.Image'
        f'{add_data}'
        f' --clean'
        f' --noconfirm'
        f' {configurator_dir / "gui.py"}'
    )

    print(f"\n执行命令:\n{cmd}\n")
    result = subprocess.run(cmd, shell=True, cwd=str(configurator_dir))
    if result.returncode == 0:
        print(f"\n✅ 打包完成: {(configurator_dir / 'dist' / 'QRCodeConfigurator.exe')}")
    else:
        print(f"\n❌ 打包失败 (exit code: {result.returncode})")


if __name__ == "__main__":
    main()
