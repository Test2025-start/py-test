import argparse
import shutil
from pathlib import Path
import os


def load_file_list(list_file: str):
    """从清单文件中读取文件名，一行一个，忽略空行和以 # 开头的行。"""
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

    print(f"[调试] 有效文件名数量：{len(file_list)}")
    return file_list


def find_file_in_directories(filename, search_dirs):
    """在指定目录列表中查找文件"""
    for search_dir in search_dirs:
        dir_path = Path(search_dir).expanduser().resolve()
        if dir_path.exists() and dir_path.is_dir():
            file_path = dir_path / filename
            if file_path.exists() and file_path.is_file():
                return file_path
    return None


def move_files(file_names, dest_dir, search_dirs=None):
    """移动文件到目标目录"""
    dest = Path(dest_dir).expanduser().resolve()

    # 目标目录不存在则创建
    if not dest.exists():
        dest.mkdir(parents=True, exist_ok=True)

    # 如果没有指定搜索目录，使用当前工作目录
    if search_dirs is None:
        search_dirs = [os.getcwd()]

    moved_count = 0
    for filename in file_names:
        # 在搜索目录中查找文件
        src = find_file_in_directories(filename, search_dirs)

        if src is None:
            print(f"[跳过] 在搜索目录中找不到文件：{filename}")
            continue

        try:
            target_path = dest / src.name
            # 检查目标文件是否已存在
            if target_path.exists():
                print(f"[警告] 目标文件已存在，将被覆盖：{target_path}")

            shutil.move(str(src), str(target_path))
            print(f"[成功] 已移动：{src} -> {target_path}")
            moved_count += 1
        except Exception as e:
            print(f"[失败] 移动文件出错：{src}，原因：{e}")

    print(f"[统计] 共成功移动 {moved_count} 个文件")


def main():
    parser = argparse.ArgumentParser(
        description="根据清单文件中的文件名批量移动文件到目标目录（支持相对路径搜索）"
    )
    parser.add_argument(
        "dest",
        help="目标目录路径（会自动创建）"
    )
    parser.add_argument(
        "list_file",
        help="包含要移动文件名的清单文件路径（每行一个文件名）"
    )
    parser.add_argument(
        "-s", "--search-dirs",
        nargs="+",
        help="搜索目录列表（可指定多个），默认为当前目录"
    )
    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="递归搜索子目录"
    )

    args = parser.parse_args()

    # 显示搜索配置
    search_dirs = args.search_dirs if args.search_dirs else [os.getcwd()]
    print(f"[配置] 搜索目录：{search_dirs}")
    print(f"[配置] 递归搜索：{'是' if args.recursive else '否'}")

    file_names = load_file_list(args.list_file)
    if not file_names:
        print("[提示] 清单文件中没有有效的文件名，程序结束。")
        return

    move_files(file_names, args.dest, search_dirs)


if __name__ == "__main__":
    main()


# 使用示例（在仓库根目录执行）：
# py -m tools.fileops.move_files_new "D:\目标目录" "tools\fileops\examples\file_list.txt"
# py -m tools.fileops.move_files_new "D:\目标目录" "tools\fileops\examples\file_list.txt" -s "D:\搜索目录1" "D:\搜索目录2"
# py -m tools.fileops.move_files_new "D:\目标目录" "tools\fileops\examples\file_list.txt" -s "D:\项目根目录" -r

