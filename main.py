# 这是一个示例 Python 脚本。

# 按 Shift+F10 执行或将其替换为您的代码。
# 按 双击 Shift 在所有地方搜索类、文件、工具窗口、操作和设置。


def print_hi(name):
    # 在下面的代码行中使用断点来调试脚本。
    print(f'Hi, {name}')  # 按 Ctrl+F8 切换断点。

def test(num):
    for i in range(num):
        i+=i
        print(i)

def sum_0_to_100():
    return sum(range(101))

    # 调用函数并打印结果
    #print(sum_0_to_100())

# 按装订区域中的绿色按钮以运行脚本。
if __name__ == '__main__':
    result = sum_0_to_100()
    print(result)

# 访问 https://www.jetbrains.com/help/pycharm/ 获取 PyCharm 帮助
