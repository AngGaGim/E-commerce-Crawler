import os
import urllib.parse
import re

"""
慢慢买价格查询测试
"""

# 给定的字符串
str_input = os.environ["MMB_SECRET"] + 'keyhttps%3A%2F%2Fnpcitem.jd.hk%2F100017492237.html%3FmethodgetHistoryTrendt1737363216796' + os.environ["MMB_SECRET"]

print(urllib.parse.unquote(str_input))

a= os.environ["MMB_SECRET"] + 'keyhttps://npcitem.jd.hk/100017492237.html?methodgetHistoryTrendt1737363216796' + os.environ["MMB_SECRET"]
print(urllib.parse.quote(a))
print(str_input)

# 要编码的 URL

# 使用 urllib.parse.quote() 编码字符串，将 / 转换为 %2F
encoded_url = urllib.parse.quote(a, safe='')

print(encoded_url)