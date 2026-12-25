import os
import hashlib

'''
验证sign和API测试
v1.0
'''

# t = 1736910096570
# appkey = "12574478"
#

# MD5 = hashlib.md5()
# MD5.update(string.encode('utf-8'))
# sign = MD5.hexdigest()
#
# print(sign)


'''
v1.0
'''
token = os.environ["TB_TOKEN"]
t = 1736910096570
appkey = "12574478"

string = f"{token}&{t}&{appkey}&"+'{"params":"{\\"bizId\\":\\"443\\",\\"resId\\":\\"36500751\\",\\"bizCode\\":\\"search\\"}"}'
MD5 = hashlib.md5()
MD5.update(string.encode('utf-8'))
sign = MD5.hexdigest()
hashlib.sha256()
print(sign)
# 转换时间戳
from datetime import datetime
_date = 1736916203156/1000
_date = datetime.fromtimestamp(_date).strftime('%Y-%m-%d %H:%M:%S')
print(_date)

'''
接口测试
'''

import requests

url = 'https://h5api.m.taobao.com/h5/mtop.tmall.kangaroo.core.service.route.aldlampservicefixedresv2/1.0/?jsv=2.7.4&appKey=12574478&t=1736910096570&sign=fc4a588fc044ed6511c32ee3a7f6ed2b&api=mtop.tmall.kangaroo.core.service.route.aldlampservicefixedresv2&type=originaljson&v=1.0&dataType=jsonp'

headers = {
    'accept': 'application/json',
    'accept-language': 'zh-CN,zh;q=0.9',
    'content-type': 'application/x-www-form-urlencoded',
    'origin': 'https://s.taobao.com',
    'cookie':os.environ["TB_COOKIE"],
    'priority': 'u=1, i',
    'referer': 'https://s.taobao.com/',
    'sec-ch-ua': '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-site',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
}

data = {
    'data': '{"params":"{\\"bizId\\":\\"443\\",\\"resId\\":\\"36500751\\",\\"bizCode\\":\\"search\\"}"}'
}

response = requests.post(url, headers=headers, data=data)

# 查看响应内容
print(response.text)



# 2025-01-15 12:43:23
# {"api":"mtop.tmall.kangaroo.core.service.route.aldlampservicefixedresv2","data":{"traceId":"2100cffb17369114667296929e0a18","resultValue":{"36500751":{"msgCode":"0","msgInfo":"Success","success":true,"data":[{"distinctId":"17363036292370001","dataSetId":42862129,"bizCode":"AAAAAAA","currentAldResId":"36500751","id":"17363036292370001","__pos__":1,"__track__":"36500751.36500751.47249366.2.1"}],"cost":0,"currentPage":0,"pageSize":0,"totalPage":0,"trackParams":{},"bottom":false,"resId":"36500751","featureValue":64}}},"ret":["SUCCESS::调用成功"],"traceId":"2100cffb17369114667296929e0a18","v":"1.0"}
