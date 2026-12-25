from services.browser_service import BrowserService
import time
import os
import pickle
import random

def save_var(var):

    with open('tb_divs.pkl', 'wb') as f:
        pickle.dump(var,f)
    print("变量已保存")

def load_var():
    with open('tb_divs.pkl', 'rb') as file:
        loaded_data = pickle.load(file)
    return loaded_data

Browser = BrowserService()
Browser.init_browser(arguments=['--no-sandbox'],incognito=True)
browser = Browser.browser
sleep_time = random.uniform(1, 5)


'''
图片搜索
'''

from DrissionPage.common import By

url = 'https://www.taobao.com/'
cookie = os.environ["TB_COOKIE"]
cookie = os.environ["TB_COOKIE"]
input_img = r"E:\price-comparator\img\test.png"


browser.get(url)
browser.set.cookies(cookie)
browser.refresh()
# 判断是否需要验证弹框

browser.wait.load_start()

while True:
    try:
        validate = browser.ele((By.XPATH,'//div[@class="J_MIDDLEWARE_FRAME_WIDGET"]/img'))
        if validate:
            print("---  获取到验证窗口 ---")
            validate.click()
        else:
            print("--- 停止监测验证窗口 ---")
            break
        time.sleep(sleep_time)
    except Exception as e:
        print("--- 停止监测验证窗口 ---")
        break

browser.wait.load_start()
time.sleep(sleep_time)
# 判断是否还需要登录
# try:
#     print("--- 获取到点击登录按钮 ---")
#     dlogin = browser.ele((By.XPATH, '//a[@data-spm="dlogin"]'))
#     dlogin.click()
#     if dlogin:
#         browser = browser.latest_tab
# except Exception as e:
#     print("获取元素失败，暂不执行")
# browser.wait(1)

if not os.path.exists(input_img):
    raise Exception("图片文件不存在")

try:
    browser.ele('tag:input@@id=image-search-custom-file-input@@type=file').input(input_img)
    time.sleep(sleep_time)
    browser.ele('tag:div@@id=image-search-upload-button').click()
    browser.wait.load_start()
except Exception as e:
    print("上传失败")
try:
    browser = browser.latest_tab
except AttributeError as e:
    print(e.args)
    # browser = browser.get_tab()

time.sleep(sleep_time)
# 执行滚动条获取动态加载元素g
browser.run_js("window.scrollTo(0, document.body.scrollHeight);")

browser.wait(1)

divs = browser.ele('tag:div@@id=content_items_wrapper').eles('xpath:./div')

x=1
for div in divs:
    try:
        shop_name = div.ele('tag:span@@class=shopNameText--DmtlsDKm').text
        shop_url = div.ele('tag:a@@class=shopName--hdF527QA').link
        goods_detail_url = div.ele('tag:a').link
        goods_title = div.ele('tag:div@@class=title--qJ7Xg_90 ').ele('tag:span').text
        price = div.ele('tag:span@@class=priceInt--yqqZMJ5a').text + div.ele(
            'tag:span@@class=priceFloat--XpixvyQ1').text
        number_of_comments = div.ele('tag:span@@class=realSales--XZJiepmt').text.replace('+', '').replace(
            '人付款', '')
        goods_pic_url = div.ele('tag:div@@class= mainPicAdaptWrapper--V_ayd2hD').ele("tag:img").link


        print(x)
        print({"shop_name": shop_name, "shop_url": shop_url, "goods_detail_url": goods_detail_url,
                         "goods_title": goods_title, "price": price, "number_of_comments": number_of_comments,
                         "goods_pic_url": goods_pic_url})
        x+=1
    except Exception as e:
        print(e.args)



# divs = browser.eles(((By.XPATH,"//div[@id='content_items_wrapper']//div[contains(@class,'search-content')]")))
# print(f"获取图片搜索列表: {len(divs)}")
#
# # 存放变量
# # save_var(divs)
#
# for div in divs:
#     print(div)
#     shop_name = div.xpath('div[contains(@class,"shopNameText")]')
#     print(shop_name)