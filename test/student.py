class Student():
    def __init__(self,name,age,score):
        self.name=name
        self.age=age
        self.score=score

    def print_score(self):
        print(self.name,self.age,self.score)

    def __str__(self):
        return f'Student:{self.name},{self.age},{self.score}'

#    def __str__(self):
#        return f'Student:{self.name},{self.age},{self.score}'
#
#    def __repr__(self):
#        return f'Student:{self.name},{self.age},{self.score}'

if __name__=='__main__':
    s1 = Student('张三',18,90)
    s2 = Student('李四',19,80)
    s3 = Student('王五',20,70)

    stu = [s1,s2,s3]

    for i in stu:
        print(i.name,i.age,i.score)
        print(i)
        i.print_score()

    #print(stu)
    #print(s1)
    #print(s3.name)
    #s1.print_score()
    #s2.print_score()
    #s3.print_score()

