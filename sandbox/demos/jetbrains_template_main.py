# 自 PyCharm 模板归档：示例脚本（非业务入口）。


def print_hi(name):
    print(f"Hi, {name}")


def test(num):
    for i in range(num):
        i += i
        print(i)


def sum_0_to_100():
    return sum(range(101))


if __name__ == "__main__":
    result = sum_0_to_100()
    print(result)
