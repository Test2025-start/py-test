"""入口：CLI + GUI 双模式"""

import argparse
import sys

def main():
    parser = argparse.ArgumentParser(
        description="QRCode 营销网站配置工具 — 一键生成 Mejuri 风格营销网站"
    )
    parser.add_argument("--config", "-c", help="JSON 配置文件路径")
    parser.add_argument("--output", "-o", default="./output", help="输出目录（默认 ./output）")
    parser.add_argument("--interactive", "-i", action="store_true", help="交互式 CLI 模式")
    args = parser.parse_args()

    # CLI 模式
    if args.config:
        from . import core
        try:
            cfg = core.load_config_json(args.config)
        except Exception as e:
            print(f"[ERROR] 无法加载配置文件: {e}")
            sys.exit(1)

        print(f"正在生成网站到 {args.output} ...")
        success, errors, warnings = core.generate_site(cfg, args.output)

        if warnings:
            for w in warnings:
                print(f"[WARN] {w}")

        if success:
            print(f"[OK] 网站生成成功: {args.output}")
            sys.exit(0)
        else:
            for e in errors:
                print(f"[ERROR] {e}")
            sys.exit(1)

    # 交互式 CLI
    if args.interactive:
        print("=== 交互式配置模式 ===")
        print("(功能开发中，请使用 GUI 模式或 --config 模式)")
        print("提示：不带参数直接运行将启动 GUI 界面")
        sys.exit(0)

    # 默认：GUI 模式
    from . import gui
    gui.main()


if __name__ == "__main__":
    main()
