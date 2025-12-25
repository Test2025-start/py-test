'''
题目描述
编写一个Python程序来处理学生的成绩数据。你需要完成以下任务：
创建一个包含5个学生数学成绩的列表
计算并输出这些成绩的平均分
找出并输出最高分和最低分
统计及格人数（假设60分及以上为及格）
'''

# 创建一个包含5个学生数学成绩的列表
scores = [85, 92, 78, 60, 88]

# 计算并输出这些成绩的平均分
average_score = sum(scores) / len(scores)
print(f"平均分: {average_score}")

# 找出并输出最高分和最低分
max_score = max(scores)
min_score = min(scores)
print(f"最高分: {max_score}")
print(f"最低分: {min_score}")

# 统计及格人数（假设60分及以上为及格）
pass_count = sum(1 for score in scores if score >= 60)
print(f"及格人数: {pass_count}")
