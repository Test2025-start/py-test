import argparse
import shutil
from pathlib import Path


def load_file_list(list_file: str):
    """从清单文件中读取文件路径，一行一个，忽略空行和以 # 开头的行。"""
    file_list = []
    path = Path(list_file).expanduser().resolve()

    # 调试信息，方便定位问题
    print(f"[调试] 读取清单文件：{path}")

    if not path.exists():
        print(f"[错误] 清单文件不存在：{path}")
        return file_list

    with path.open("r", encoding="utf-8") as f:
        for raw_line in f:
            print(f"[调试] 原始行：{repr(raw_line)}")
            line = raw_line.strip()
            if not line or line.startswith("#"):
                print(f"[调试] 忽略行：{repr(raw_line)}")
                continue
            file_list.append(line)

    print(f"[调试] 有效文件路径数量：{len(file_list)}")
    return file_list


def move_files(file_paths, dest_dir):
    dest = Path(dest_dir).expanduser().resolve()

    # 目标目录不存在则创建
    if not dest.exists():
        dest.mkdir(parents=True, exist_ok=True)

    for file_str in file_paths:
        src = Path(file_str).expanduser().resolve()

        if not src.exists():
            print(f"[跳过] 找不到文件：{src}")
            continue
        if not src.is_file():
            print(f"[跳过] 不是普通文件：{src}")
            continue

        try:
            target_path = dest / src.name
            shutil.move(str(src), str(target_path))
            print(f"[成功] 已移动：{src} -> {target_path}")
        except Exception as e:
            print(f"[失败] 移动文件出错：{src}，原因：{e}")


def main():
    parser = argparse.ArgumentParser(
        description="根据清单文件中的文件路径批量移动文件到目标目录"
    )
    parser.add_argument(
        "dest",
        help="目标目录路径（会自动创建）"
    )
    parser.add_argument(
        "list_file",
        help="包含要移动文件路径的清单文件路径（每行一个文件路径）"
    )

    args = parser.parse_args()
    file_paths = load_file_list(args.list_file)
    if not file_paths:
        print("[提示] 清单文件中没有有效的文件路径，程序结束。")
        return

    move_files(file_paths, args.dest)


if __name__ == "__main__":
    main()


# 应用： py .\move_files.py "D:\Git\bigdata-operation-cost\oc-dw\src\main\subitem\offline\kernel" "file_list.txt"