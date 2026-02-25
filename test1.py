# import pandas as pd
#
# print(pd.__version__)
import os
from os import write

import pandas as pd

# 创建两个Series对象
# series_apples = pd.Series([1, 3, 7, 4])
# series_bananas = pd.Series([2, 6, 3, 5])
# series_test = pd.Series([4, 8, 12, 17,21])

# 将两个Series对象相加，得到DataFrame，并指定列名
# df = pd.DataFrame({ 'Apples': series_apples, 'Bananas': series_bananas, 'test': series_test })

# df = pd.read_excel('D:/download/result.xlsx')
# 显示DataFrame
#print(series_test[1])

# print(df)

#class Solution:
#    def climbStairs(self, n: int) -> int:
#        a, b = 1, 1
#        for _ in range(n - 1):
#            a, b = b, a + b
#        return b
#
#sol = Solution()
#
#df = sol.climbStairs(4)
#print(df)


#names = ['Bob','Tom','alice','Jerry','Wendy','Smith']
#new_names = [name.upper() for name in names if len(name)>3]
#print(new_names)
#
#
#int_demo = [1,2,3,4,5,6,7,8,9,10]
#int_filter = [int_test for int_test in int_demo if int_test >5 ]
#
#print(int_filter)
#
#
#int_demo1 = [1,2,3,4,5,6,7,8,9,10]
#int_filter1 = [int_test1 for int_test1 in int_demo1 if int_test1 in [3,4,100,200]]
#
#print(int_filter1)
#
#
#
#listdemo = ['Google','Runoob', 'Taobao']
## 将列表中各字符串值为键，各字符串的长度为值，组成键值对
#newdict = {key:len(key) for key in listdemo}
#print(newdict)


# 打开目录的
#file_path = r'D:\599663\tylaChoi\py-test\file_demo.sql'
#str=r"545"

#with open(file_path,'a+') as fp:
#    print(fp.name)

#    #file_demo = open(file_path, 'a+')
#    fp.write('\n' + str)
#    fp.seek(0)
#    print(fp.read())
#    #print(fp.readline())

#curr_dir = os.getcwd()
#print(curr_dir)


#test = os.getcwd()
#print(test)

list = [1,2,3,4,5,6,7,8,9,10]
it = iter(list)
#while True:
#    print(next(it))

for x in it:
    print(x)