import os
import logging
import re
import time

from DrissionPage.errors import ContextLostError

from core.errors.crawl import JDProductRemoval
from core.utils.control_time import random_sleep
from models.goods.base_goods import CawlPlatform
from models.goods.goods import JDDatasets, DetailDatasets
from services.browser_service import BrowserService
from services.database.database_service import DatabaseService

Browser = BrowserService()

class JDCrawlDetailService:

    def __init__(self):
        self.more_type_urls = list()
        self.more_type = list()
        self.more_type_img_url = list()
        self.more_type_retail_price = list()
        self.more_type_net_price = list()
        self.detail_img_urls = list()

    def init_browser(self, goods_list_item):
        try:
            Browser.init_browser(arguments=['--no-sandbox'], incognito=True)
            self.browser = Browser.browser
            self.crawled_num = 0
            self.init_tab = self.browser.latest_tab
            self.init_tab.get(goods_list_item["sku_url"])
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
            return self.init_browser(goods_list_item["sku_url"])

    def get_cookie(self):
        # todo： 从数据库中读取cookie
        cookie = os.environ["JD_COOKIE"]
        return cookie

    def get_more_type(self, goods_list_item):
        try:
            choose_attrs = self.page.ele("tag:div@id=choose-attrs")
            dd = choose_attrs.ele("tag:div@class=dd")
            divs = dd.eles("xpath:./div")

            for div in divs:
                self.more_type_urls.append(div.attr("data-sku"))
                self.more_type.append(div.attr("data-value"))
        except Exception as e:
            error = str(e).replace("\n", "")
            logging.info(f"京东爬虫：商品可能已经下架 -- {error}")
            raise JDProductRemoval

    def get_more_type_detail(self):
        # 判断商品是规格是一个还是多个
        if len(self.more_type_urls) > 0:
            logging.info("京东爬虫：多个规格")
            for url in self.more_type_urls:
                random_sleep()
                # 切换不同规格的商品
                self.page.get(f"https://item.jd.com/{url}.html#crumb-wrap")
                self.more_type_img_url.append(self.page.ele("tag:img@id=spec-img").link)
                try: self.get_double_money()
                except Exception as e:
                    try: self.get_one_money()
                    except Exception as e: self.get_subsidized_price()
        else:
            self.more_type_img_url.append(self.page.ele("tag:img@id=spec-img").link)
            logging.info("京东爬虫：就一个规格")
            try: self.get_double_money()
            except Exception as e:
                try: self.get_one_money()
                except Exception as e: self.get_subsidized_price()

        logging.info(f"京东爬虫：获取的类型链接个数：{len(self.more_type_urls)},商品类型个数：{len(self.more_type)},"
                     f"商品图片链接个数：{len(self.more_type_img_url)},商品零售价个数：{len(self.more_type_retail_price)},"
                     f"商品到手价个数：{len(self.more_type_net_price)}")

        logging.info(f"京东爬虫：商品类型链接：{self.more_type_urls}")
        logging.info(f"京东爬虫：商品类型：{self.more_type}")
        logging.info(f"京东爬虫：商品各类图片链接：{self.more_type_img_url}")
        logging.info(f"京东爬虫：商品零售价：{self.more_type_retail_price}")
        logging.info(f"京东爬虫：商品到手价：{self.more_type_net_price}")

    def get_one_money(self):
        """
        京东的价格只有一个
        """
        self.more_type_retail_price.append(
            re.search(r"(\d+\.\d+)", self.page.ele("tag:span@class=p-price").text.replace("￥", "")).group(1))
        self.more_type_net_price.append(
            re.search(r"(\d+\.\d+)", self.page.ele("tag:span@class=p-price").text.replace("￥", "")).group(1))
        logging.info("京东爬虫：获取单个价格")

    def get_double_money(self):
        """
        京东的价格有两个，到手价和销售价
        """
        self.more_type_retail_price.append(
            re.search(r"(\d+\.\d+)", self.page.ele("tag:span@class=finalPrice").text.replace("￥", "")).group(1))
        self.more_type_net_price.append(
            re.search(r"(\d+\.\d+)", self.page.ele("tag:span@class=p-price jdPrice").text.replace("￥", "")).group(1))
        logging.info("京东爬虫：获取到手价")

    def get_subsidized_price(self):
        """
        京东的补贴价
        """
        self.more_type_retail_price.append(
            re.search(r"(\d+\.\d+)", self.page.ele("tag:span@class=p-price msbtPrice").text.replace("￥", "")).group(1))
        self.more_type_net_price.append(
            re.search(r"(\d+\.\d+)", self.page.ele("tag:span@class=dailyPrice").text.replace("￥", "")).group(1))
        logging.info("京东爬虫：获取补贴价")

    def get_detail_img_urls(self):
        for i in range(1, 30):
            time.sleep(0.7)
            self.page.run_js(f"window.scrollTo(0, {i * 400});")

        sleep_time = random_sleep()
        div = self.page.ele("tag:div@id=J-detail-content")
        images = div.eles("tag:img")
        for img in images:
            img_url = img.link
            self.detail_img_urls.append(img_url)

        logging.info(f"京东爬虫：详情页详情图链接：{self.detail_img_urls}")

    def format_data(self, goods_list_item):
        """
        """
        data_list = list()
        # 判断规格，是单个还是多个
        if len(self.more_type_urls) > 0:
            for i in range(len(self.more_type_urls)):
                data_list.append(
                    DetailDatasets(
                        list_goods_id=goods_list_item['id'],
                        main_img_url=self.more_type_img_url[i],
                        specification=self.more_type[i],
                        sales=goods_list_item['number_of_payments'],
                        platform=CawlPlatform.JD.value,
                        sku_id=goods_list_item['sku_id'],
                        sku_url=goods_list_item['sku_url'],
                        retail_price=self.more_type_retail_price[i],
                        net_price=self.more_type_net_price[i]).to_dict()
                )
        else:
            data_list.append(
                DetailDatasets(
                    list_goods_id=goods_list_item['id'],
                    main_img_url=self.more_type_img_url[0],
                    specification="暂无",
                    sales=goods_list_item['number_of_payments'],
                    platform=CawlPlatform.JD.value,
                    sku_id=goods_list_item['sku_id'],
                    sku_url=goods_list_item['sku_url'],
                    retail_price=self.more_type_retail_price[0],
                    net_price=self.more_type_net_price[0]).to_dict()
            )
        return data_list

    def run(self, goods_list_item):
        # 转换为字典类型，并添加 sku_id
        if isinstance(goods_list_item, JDDatasets):
            goods_list_item = goods_list_item.to_dict()
            goods_list_item['sku_id'] = re.search(r"(\d+)", goods_list_item['sku_url']).group(1)
        logging.info(f"京东爬虫：目标商品{goods_list_item}\n")

        # 初始化浏览器
        self.init_browser(goods_list_item)

        # 确认切换到京东详情页标签页
        self.page = self.browser.latest_tab

        # 获取多规格
        sleep_time = random_sleep()
        self.get_more_type(goods_list_item)

        # 获取该商品的详情图
        self.get_detail_img_urls()

        # 获取该商品所有规格的详情信息
        self.get_more_type_detail()

        # 格式化数据
        data_list = self.format_data(goods_list_item)
        DatabaseService.write_detail_datasets("jd", data_list)
        DatabaseService.update_jd_detail_search_is_finished(goods_list_item, self.detail_img_urls)

        sleep_time = random_sleep()
        time.sleep(1000000)
