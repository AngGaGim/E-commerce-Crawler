import os
import hashlib

'''
与main.js 一致
推理正确的代码，勿动
sign v1.0
'''
token = os.environ["TB_TOKEN"]
t = 1736909128631
appkey = "12574478"
params = {
    "redId":'34667024',
    "bizId":"443"
}
string = f"{token}&{t}&{appkey}&"+'{"params":"{\\"resId\\":\\"33969752\\",\\"bizId\\":\\"443\\"}"}'
MD5 = hashlib.md5()
MD5.update(string.encode('utf-8'))
sign = MD5.hexdigest()

print(sign)