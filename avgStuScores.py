#描述：
#编写一个Python程序，要求用户输入一组学生的成绩（可以是任意数量的成绩），然后计算并输出这些成绩的平均分。假设输入的成绩都是有效的整数，并且用户可以通过输入一个特定的值（例如-1）来结束输入。   提示：
#使用while循环来持续接收用户输入的成绩，直到用户输入结束标志（例如-1）。
#使用一个列表来存储所有输入的成绩。
#使用sum()函数和len()函数来计算平均分。
#输出结果时，保留两位小数。

#定义函数
def avg_stu_scores():
    scores = []
    while True:
        score = int(input("请输入学生成绩："))
        if score == -1:
            break
        scores.append(score)
    if len(score) == 0:
        print("没有输入城际或者按-1退出")
    elif len(scores) > 0:avg_score = sum(scores) / len(scores)
    print(avg_score)

if __name__ == '__main__':
    avg_stu_scores()
