
"""定义一个学生管理类"""
class StudentManager():
    def __init__(self,name,age,score):
        self.name = name
        self.age = age
        self.score = score

    def __str__(self):
        return f'({self.name},{self.age},{self.score})'

    def __repr__(self):
        return f'({self.name},{self.age},{self.score})'

stus = [StudentManager('lisi',18,18.0),StudentManager('ww',18,18.0),StudentManager('zs',18,18.0),StudentManager('zl',18,18.0)]

"""定义一个添加学生方法"""
def add_stu():
    while True:
        name = input('请输入学生姓名：')
        while True:
            age = input('请输入学生年龄：')
            if age.isdigit():
                age = int(age)
                break
            else:
                print('请输入数字')
        while True:
            score = input("请输入学生成绩：")
            if score.isdigit():
                score = float(score)
                break
            else:
                print('请输入数字')
        stu = StudentManager(name,age,score)
        stus.append(stu)

        while True:
            choice = input('是否继续添加？y/n')
            if choice.lower() == 'n' or choice.lower() == 'y':
                break
            else:
                print('输入有误，请重新输入')
        if choice.lower() == 'n':
            break
    #print(stus)

"""查看所有学生方法"""
def select_stu():
    print(f"所有学生信息如下:{stus}")
    return stus

"""查找学生（按姓名）"""
def find_stu():
    find_stu_list = []
    #if name != None:
    #    name = name
    #    #name = input("请输入要查询的学生姓名：")
    while True:
        find_stu_tmp = []
        name = input("请输入要查询的学生姓名：")
        for stu in stus:
            if stu.name == name:
                print(f"找到学生{stu}")
                #return stu
                if stu not in find_stu_list:
                    find_stu_list.append(stu)
                find_stu_tmp.append(stu)
                break
        if len(find_stu_tmp) == 0:
                print("没有找到该学生")
                #return None
        while True:
            choice = input("是否继续查找？y/n")
            if choice.lower() == 'n' or choice.lower() == 'y':
                break
            else:
                print("输入错误，请重新输入。是否继续查找？y/n")
        if choice.lower() == 'n':
            break

    if len(find_stu_list) > 0:
        print(f"您查询的所有学生信息如下:{find_stu_list}")
        return find_stu_list
    else:
        print(f"您本次没有查找到学生")
        return None

"""删除学生方法"""
def del_stu():
    #name = input("请输入要删除的学生姓名：")

    del_stus_list = find_stu()
    if del_stus_list == None:
        return
    while True:
        choice = input(f"您确认删除如下的所有学生信息吗:{del_stus_list}？y/n")
        if choice.lower() == 'n':
            break
        elif choice.lower() == 'y':
            for stu in del_stus_list:
                stus.remove(stu)
            print(f"您已成功删除学生信息:剩余学生信息如下:{stus}")
            break
        else:
            print('输入有误，请重新输入')
    #len_stu = len(stus)
    #for i in range(len_stu):
    #    stu = stus[i]
    #    if stu.name == name:
    #        del stus[i]



"""主方法"""
if __name__ == '__main__':
    print(
        "1:添加"
        "2:查找"
        "3:查询全部"
        "4:删除"
    )
    input_demo = input("请输入您的选项")
    if input_demo == '1':
        add_stu()
    elif input_demo == '2':
        find_stu()
    elif input_demo == '3':
        select_stu()
    elif input_demo == '4':
        del_stu()
    else:
        print('输入有误，请重新输入')
    #def add_stu():
    #    stus = []
    #    while True:
    #        stu = StudentManager(input('请输入学生姓名：'),input('请输入学生年龄：'),input('请输入学生成绩：'))
    #        stus.append(stu)
#
    #        while True:2
    #            choice = input('是否继续添加？y/n')
    #            if choice.lower() == 'n' or choice.lower() == 'y':
    #                break
    #            elif choice.lower() != 'y':
    #                print('输入有误，请重新输入')
    #        if choice.lower() == 'n':
    #            break
    #    print(stus)


    #add_stu()
    #print(stus)
    #select_stu()
    #find_stu()
    #del_stu()
    #s1 = StudentManager('张三',18,90)
    #s2 = StudentManager('李四',19,80)
    #s3 = StudentManager('王五',20,70)
#
    #stu = [s1,s2,s3]
#
    #print(stu)
    #print(s1)



## 创建列表
#stu = [s1, s2, s3]
#
## 访问元素
#stu[0]        # 第一个学生
#stu[-1]       # 最后一个学生
#
## 修改元素
#stu[0] = new_student
#
## 添加元素
#stu.append(s4)           # 在末尾添加
#stu.insert(1, s4)        # 在指定位置插入
#
## 删除元素
#stu.remove(s1)           # 移除指定对象
#del stu[0]               # 删除指定索引
#last = stu.pop()         # 弹出最后一个
#
## 查找
#len(stu)                 # 列表长度
#s1 in stu                # 判断是否存在


#任务 1：创建学生类
#创建一个 Student 类，包含：
#属性：姓名（name）、年龄（age）、分数（score）
#方法：__str__（返回格式化字符串）
#任务 2：实现菜单功能
#创建一个简单的菜单系统，用户可以：
#添加学生
#查看所有学生
#查找学生（按姓名）
#删除学生（按姓名）
#退出程序
#任务 3：使用列表存储学生
#将所有学生对象保存在一个列表中
