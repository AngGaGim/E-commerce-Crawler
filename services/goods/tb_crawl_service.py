# from core.utils.llm import judge_goods_title
import DrissionPage.errors
from core.errors.crawl import TBLoginError, TBValidatePorcessError
from models.goods.base_goods import ShopType
from models.goods.goods import Goods, TBDatasets, CrawlType, CrawlStatus
from services.browser_service import BrowserService

from extensions.ext_database import db
from extensions.ext_storage import storage
from DrissionPage.common import By
from DrissionPage.errors import ContextLostError
from typing import Union

import requests
import os
import time
import random

from services.database.database_service import DatabaseService

Browser = BrowserService()

url = 'https://www.taobao.com/'


class TBCrawlService:

    def __init__(self):
        self.init_browser()

    def init_browser(self):
        try:
            Browser.init_browser(arguments=['--no-sandbox'], incognito=True)
            self.browser = Browser.browser
            self.crawled_num = 0
            self.init_tab = self.browser.latest_tab
            self.init_tab.get(url)
            cookie = self.get_cookie()
            self.init_tab.set.cookies(cookie)
            self.init_tab.refresh()
            self.init_tab.wait.load_start()
            # todo:检验是否登录成功，可能存在因网络原因加载过慢

            # 设置随机滚动
            self.init_tab.run_js(f"window.scrollTo(0, {random.randint(20, 100)});")
            time.sleep(self.sleep_time())
            # 处理验证窗口
            self.deal_validate_iframe()

        except ContextLostError as e:
            print(e)
            # todo: 删除旧的浏览器窗口
            return self.init_browser()

    def sleep_time(self):
        return random.uniform(1, 5)

    def get_cookie(self):
        # todo： 从数据库中读取cookie
        cookie = os.environ["TB_COOKIE"]
        return cookie

    def deal_validate_iframe(self):
        # 处理登陆失败
        click_nums = 0
        while True:
            try:
                validate = self.init_tab.ele((By.XPATH, '//div[@class="J_MIDDLEWARE_FRAME_WIDGET"]/img'))
                if validate:
                    print("---  获取到验证窗口 ---")
                    click_nums+=1
                    validate.click()
                else:
                    print("--- 停止监测验证窗口 ---")
                    break
                if click_nums == 10:
                    # todo:当连续点击次数为10次，执行滚动条操作
                    pass
                time.sleep(self.sleep_time())

            except Exception as e:
                print("--- 停止监测验证窗口 ---")
                break
        self.init_tab.wait.load_start()
        time.sleep(self.sleep_time())

    def run(self, goods_item: Union[Goods, dict], current_retries=1):
        if current_retries > 3:
            raise Exception("重试次数超过三次")

        if isinstance(goods_item, Goods):
            goods_item = goods_item.to_dict()
        print(goods_item)

        # 确认切换到淘宝主页标签页
        self.page = self.browser.latest_tab
        start_time = time.time()
        # 下载图片
        input_img = self._download_img(goods_item['main_img_url'])

        # 图片搜索
        self.page.ele('tag:input@@id=image-search-custom-file-input@@type=file').input(input_img)
        time.sleep(self.sleep_time())
        self.page.ele('tag:div@@id=image-search-upload-button').click()
        self.page.wait.load_start()

        try:
            # 跳转到图片搜索页面
            self.page = self.browser.latest_tab
        except AttributeError as e:
            print(e)

        end_time = time.time()
        print(f"图片搜索耗时: {end_time-start_time}")

        sleep_time = self.sleep_time()
        time.sleep(sleep_time)
        print(f"强制等待耗时: {sleep_time}")

        print(self.page.url)

        if 'login' in self.page.url:
            error = f"商品{goods_item['id']}采集淘宝平台列表失败: cookie is invalid"
            print(error)
            # 关闭当前标签页
            self.page.close()
            raise TBLoginError(error)
        elif 'www.taobao.com' in self.page.url:
            error = f'出现验证滑块仍存在'
            print(error)
            raise TBValidatePorcessError(error)

        divs = self.page.eles(
            ((By.XPATH, "//div[@id='content_items_wrapper']//div[contains(@class,'search-content')]")))
        search_nums = len(divs)
        print(f"获取图片搜索列表: {search_nums}")

        for i in range(1, 15):
            time.sleep(0.7)
            self.page.run_js(f"window.scrollTo(0, {i * 500});")

        # 直接滑动滚动条道底部会导致后面元素未加载完全
        # self.page.run_js("window.scrollTo(0, document.body.scrollHeight);")

        divs = self.page.ele('tag:div@@id=content_items_wrapper').eles('xpath:./div')
        datasets = []

        start_time=time.time()
        for idx, div in enumerate(divs,start=1):
            try:

                shop_name = div.ele('tag:span@@class=shopNameText--DmtlsDKm').text
                shop_url = div.ele('tag:a@@class=shopName--hdF527QA').link
                goods_detail_url = div.ele('tag:a').link
                goods_title = div.ele('tag:div@@class=title--qJ7Xg_90 ').ele('tag:span').text
                price = div.ele('tag:span@@class=priceInt--yqqZMJ5a').text + div.ele(
                    'tag:span@@class=priceFloat--XpixvyQ1').text

                try:
                    number_of_comments = div.ele('tag:span@@class=realSales--XZJiepmt').text.replace('+', '').replace(
                        '人付款', '')
                except:
                    number_of_comments = ''

                goods_pic_url = div.ele('tag:div@@class= mainPicAdaptWrapper--V_ayd2hD').ele("tag:img").link

                # 判断店铺类型
                shop_type = self.classify_shop(shop_name)

                # 判断品牌
                # is_same_brand = ""
                # is_same_brand = self.classify_title(goods_item['brand'], goods_title)

                # 是否低于供应价
                # below_supple_price = True if float(price) < float(goods_item['supply_price']) * 1.03 else False

                activity_tags = ""
                goods_tags = ""
                shipping_location = ""

                temp_dict = {
                    # "task_id": goods_item['tb_task_id'],
                    "num": idx,
                    "main_goods_id": goods_item['goods_id'],

                    "title": goods_title, "main_img_url": goods_pic_url, "sku_url": goods_detail_url,
                    "number_of_payments": number_of_comments,
                    "activity_tags": activity_tags,
                    "goods_tags": goods_tags,
                    "shipping_location": shipping_location,

                    "shop_name": shop_name, "shop_url": shop_url, "shop_type": shop_type,
                    "lowest_price": price,
                    "detail_task_status": CrawlStatus.WAITING.value

                }

                print(temp_dict)
                datasets.append(temp_dict)

                if idx + 1 == len(divs) - 1:
                    print("列表采集结束")
                    break
            except Exception as e:
                print(f"商品{goods_item['goods_id']}列表采集第{idx}个发生错误:{str(e)}")
                if len(divs) - len(datasets) < 5:
                    break

        print(f"遍历列表耗时: {time.time()-start_time}")


        DatabaseService.write_datasets('tb', datasets)

        # 关闭标签页
        self.page.close()
        return current_retries

    def _download_img(self, url) -> str:
        # 获取存储路径
        img_storage_path = storage.get_full_path('img')

        # 创建目录，如果目录不存在
        os.makedirs(img_storage_path, exist_ok=True)

        # 获取图片的内容
        response = requests.get(url)

        # 检查请求是否成功
        if response.status_code == 200:
            # 从URL中提取图片文件名
            img_name = f'{url.split("/")[-1]}.jpg'

            # 构建完整的保存路径
            img_save_path = os.path.join(img_storage_path, img_name)

            # 保存图片到指定路径
            with open(img_save_path, 'wb') as file:
                file.write(response.content)

            # 返回图片的保存路径
            return img_save_path
        else:
            # 如果请求失败，则返回错误信息
            return f"Failed to download image. Status code: {response.status_code}"

    def classify_title(self, brand, goods_title):
        # res = judge_goods_title(brand, goods_title)
        res = ""

        if isinstance(res, str):
            res = res.replace("：", "").replace('“', "")
        print(res)
        if 'true' in res or 'True' in res:
            return True
        else:
            return False

    def classify_shop(self, shop_name):
        """
        对店铺进行筛选
        :param all_data: 数据
        :return: 分别返回旗舰店数据和个人店铺数据
        """

        if '旗舰店' in shop_name or '天猫国际' in shop_name or '百亿补贴频道' in shop_name:
            return ShopType.OFFCIAL.value
        else:
            return ShopType.PERSONAL.value


if __name__ == '__main__':
    service = TBCrawlService()
