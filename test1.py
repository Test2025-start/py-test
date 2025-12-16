# import pandas as pd
#
# print(pd.__version__)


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

class Solution:
    def climbStairs(self, n: int) -> int:
        a, b = 1, 1
        for _ in range(n - 1):
            a, b = b, a + b
        return b

sol = Solution()

df = sol.climbStairs(4)
print(df)