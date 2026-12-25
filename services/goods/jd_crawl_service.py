import logging
import os
import random
import time
from typing import Union

import requests
from DrissionPage.errors import ContextLostError

from core.errors.crawl import JDNoMatchingGoodsBeSearchedError
from core.utils.control_time import random_sleep
from extensions.ext_storage import storage
from models.goods.base_goods import ShopType
from models.goods.goods import Goods
from services.browser_service import BrowserService
from services.database.database_service import DatabaseService

Browser = BrowserService()

url = 'https://www.jd.com/'


class JDCrawlService:
    def __init__(self):
        # 初始化浏览器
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
            # self.init_tab.run_js(f"window.scrollTo(0, {random.randint(20, 100)});")
            # time.sleep(self.sleep_time())

        except ContextLostError as e:
            logging.error(f"京东爬虫：初始化浏览器发生错误：{e}")
            self.browser.close()
            return self.init_browser()

    def get_cookie(self):
        # todo： 从数据库中读取cookie
        cookie = os.environ["JD_COOKIE"]
        return cookie

    def _download_img(self, url, save_path) -> str:
        # 获取存储路径
        img_storage_path = storage.get_full_path(save_path)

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

    def search_by_pic(self, input_img):
        """
        进行图片搜索
        :param jd_tab: 页面
        :param data: 数据
        :return:
        """
        self.init_tab.ele("tag:input@@class=upload-trigger").input(input_img)
        random_sleep()

    def get_all_data(self):
        """
        取整个页面的所有数据，并只选择旗舰店
        :return: 返回一个所有数据的数组
        """
        # 对页面进行下拉操作
        self.page.wait(0.5)
        for i in range(1, 15):
            time.sleep(0.7)
            self.page.run_js(f"window.scrollTo(0, {i * 500});")

        lis = self.page.ele("tag:ul@@class=gl-warp clearfix ").eles("tag:li")
        # 找到全部的店铺
        all_data = list()
        for li in lis:
            try:
                shop_name = li.ele('tag:span@@class=J_im_icon').ele('tag:a').text
                if '海外京东自营旗舰店' in shop_name or '京东自营专区' in shop_name or '官方旗舰店' in shop_name:
                    shop_url = li.ele('tag:span@@class=J_im_icon').ele('tag:a').link
                    goods_title = li.ele('tag:div@@class=p-name p-name-type3').ele('tag:a').text
                    price = 0 if li.ele('tag:div@@class=p-price').text.replace('￥', '') == '暂无报价' else li.ele(
                        'tag:div@@class=p-price').text.replace('￥', '')
                    number_of_comments = li.ele('tag:div@@class=p-commit').ele('tag:a').text.replace('+', '')
                    goods_pic_url = li.ele('xpath:./div/div/a/img').link
                    goods_detail_url = li.ele('xpath:./div/div/a').link

                    logging.info(f"{shop_name},{shop_url},{goods_detail_url},{goods_title},"
                                 f"{price},{number_of_comments},{goods_pic_url}")

                    all_data.append({"shop_name": shop_name, "shop_url": shop_url, "goods_detail_url": goods_detail_url,
                                     "goods_title": goods_title, "price": price,
                                     "number_of_comments": number_of_comments,
                                     "goods_pic_url": goods_pic_url})
            except Exception as e:
                logging.error(f"京东爬虫：列表页数据存在未加载，主动丢弃")
                error = str(e).replace("\n", "")
                logging.error(f"京东爬虫：异常：{error}")

        logging.info(f"京东爬虫：获取的所有数据：{all_data}\n")
        return all_data

    def format_data(self, goods_item, flagship_store_data):
        """
        对数据进行格式化
        :param data: 供应商提供的数据
        :param flagship_store_data: 所有旗舰店的数据
        :return: 整理后的数据
        """
        store_final_data = list()
        num = 1
        for page_data in flagship_store_data:

            shop_type = ShopType.OFFCIAL.value if '旗舰店' in page_data['shop_name'] else ShopType.SELF_OPERATED.value
            store_final_data.append({"main_goods_id": goods_item['goods_id'],
                                     "num": num,
                                     "main_img_url": goods_item['goods_pic_url'],
                                     "title": page_data['goods_title'],
                                     "sku_url": page_data['goods_detail_url'],
                                     "number_of_payments": page_data['number_of_comments'],
                                     "shop_name": page_data['shop_name'],
                                     "shop_url": page_data['shop_url'],
                                     "shop_type": shop_type,
                                     "lowest_price": page_data['price'],
                                     "detail_task_status": "waiting"})
            num += 1

        logging.info(f"京东爬虫：对数据进行格式化后的结果：{store_final_data}\n")
        return store_final_data

    def run(self, goods_item: Union[Goods, dict], current_retries=1):
        if current_retries > 3:
            raise Exception("重试次数超过三次")

        if isinstance(goods_item, Goods):
            goods_item = goods_item.to_dict()
        logging.info(f"京东爬虫：目标商品{goods_item}\n")

        # 确认切换到京东主页标签页
        self.page = self.browser.latest_tab

        # 下载图片
        start_time = time.time()
        input_img = self._download_img(goods_item['main_img_url'], 'img/jd_target')
        logging.info(f"京东爬虫：目标商品主图存放位置：{input_img}\n")

        # 使用图片进行搜索
        sleep_time = random_sleep()
        logging.info(f"京东爬虫：强制等待耗时：{sleep_time}")
        self.search_by_pic(input_img)
        end_time = time.time()
        logging.info(f"京东爬虫：图片搜索耗时：{end_time - start_time}")

        sleep_time = random_sleep()
        logging.info(f"京东爬虫：强制等待耗时：{sleep_time}")

        # 获取整个页面的价格，并进行筛选，过滤所有的个人店铺
        sleep_time = random_sleep()
        flagship_store_data = self.get_all_data()

        # 对数据进行格式化
        sleep_time = random_sleep()
        datasets = self.format_data(goods_item, flagship_store_data)
        if len(datasets) > 0:
            DatabaseService.write_datasets('jd', datasets)
            self.page.close()
        else:
            error = "京东爬虫：京东没有匹配的商品"
            logging.error(error)
            self.page.close()
            raise JDNoMatchingGoodsBeSearchedError()

