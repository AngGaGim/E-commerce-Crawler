import os
from services.browser_service import BrowserService
import time

Browser = BrowserService()

Browser.init_browser(arguments=['--no-sandbox'],incognito=True)
browser = Browser.browser


'''
图片搜索
'''


url = 'https://www.jd.com/'
cookie = os.environ["JD_COOKIE"]
input_img = r"E:\price-comparator\img\test.png"

# todo: 判断图片文件是否存在

browser.get(url)
browser.set.cookies(cookie)
browser.refresh()
browser.ele("tag:input@@class=upload-trigger").input(input_img)

# 可能出现上传失败
# todo: 判断是否上传成功，即页面是否有跳转
browser.wait(2,5)

browser.run_js("window.scrollTo(0, document.body.scrollHeight);")
lis = browser.ele("tag:ul@@class=gl-warp clearfix ").eles("tag:li")
print(len(lis))

