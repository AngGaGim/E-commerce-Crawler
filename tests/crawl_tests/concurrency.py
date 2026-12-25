import os
'''

测试一个平台对应一个浏览器的并发爬虫

'''
import DrissionPage

from services.browser_service import BrowserService
import time




'''
图片搜索
'''

def tb_crawl():
    Browser = BrowserService()

    Browser.init_browser(arguments=['--no-sandbox'], incognito=True)
    browser = Browser.browser

    url = 'https://www.taobao.com/'
    cookie = os.environ["TB_COOKIE"]

    input_img = r"E:\price-comparator\img\downloaded_image.jpg"

    browser.get(url)
    browser.set.cookies(cookie)
    browser.refresh()

    browser.ele('tag:input@@id=image-search-custom-file-input@@type=file').input(input_img)
    browser.ele('tag:div@@id=image-search-upload-button').click()

def jd_crawl():
    Browser = BrowserService()

    Browser.init_browser(arguments=['--no-sandbox'], incognito=True)
    browser = Browser.browser

    url = 'https://www.jd.com/'
    cookie = os.environ["JD_COOKIE"]
    input_img = r"E:\price-comparator\img\downloaded_image.jpg"

    browser.get(url)
    browser.set.cookies(cookie)
    browser.refresh()
    browser.ele("tag:input@@class=upload-trigger").input(input_img)


def task(port):
    from DrissionPage import ChromiumPage,ChromiumOptions

    co = ChromiumOptions()
    co.auto_port()
    # co.set_local_port(port)
    page = ChromiumPage(co)

    page.get(url='https://www.baidu.com')

from concurrent.futures import ThreadPoolExecutor
import threading


with ThreadPoolExecutor(max_workers=2) as executor:
    # future1 = executor.submit(task,9222)
    # future2 = executor.submit(task,9223)
    future1 = executor.submit(jd_crawl)
    future2 = executor.submit(tb_crawl)
    result1 = future1.result()  # 获取任务结果
    result2 = future2.result()  # 获取任务结果
