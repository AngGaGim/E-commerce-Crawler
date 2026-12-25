import os
import requests

url = 'https://tool.manmanbuy.com/api.ashx'

headers = {
    'Accept': '*/*',
    'Accept-Language': 'zh-CN,zh;q=0.9',
    'Authorization': os.environ["MMB_AUTHORIZATION"],
    'Connection': 'keep-alive',
    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
    'Cookie': os.environ["MMB_COOKIE"],
    'Origin': 'https://tool.manmanbuy.com',
    'Referer': 'https://tool.manmanbuy.com/HistoryLowest.aspx?url=https%3A%2F%2Fnpcitem.jd.hk%2F100017492237.html%3F',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
    'X-Requested-With': 'XMLHttpRequest',
    'sec-ch-ua': '"Google Chrome";v="125", "Chromium";v="125", "Not.A/Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
}

data = {
    'method': 'getHistoryTrend',
    'key': 'https://npcitem.jd.hk/100017492237.html?',
    't': '1737392212374',
    'token': os.environ["MMB_TOKEN"]
}

response = requests.post(url, headers=headers, data=data)

# 打印响应内容
print(response.text)
