import os
import ast
from pprint import pprint
from core.errors.crawl import TBLoginError, TBValidatePorcessError, TBGoodsNotFoundError
from models.goods.base_goods import ShopType
from models.goods.goods import Goods, TBDatasets, CrawlType, CrawlStatus, DetailDatasets
from services.browser_service import BrowserService
from services.database.database_service import DatabaseService
from services.filter_service import FilterService

from extensions.ext_database import db
from DrissionPage.common import By
from DrissionPage.errors import ElementNotFoundError, PageDisconnectedError
from typing import Union

from urllib.parse import urlparse, parse_qs
from fake_useragent import UserAgent

import requests
import time
import random
import hashlib
import json
import urllib
import re

'''
爬取淘宝详情页
'''


class TBCrawlDetailService:

    def __init__(self):
        pass

    def sleep_time(self):
        return random.uniform(1, 5)

    def get_cookie(self):
        # todo: 从数据库中读取cookie
        cookie = os.environ["TB_COOKIE"]
        return cookie

    def run(self, list_goods_item: TBDatasets, current_retries: int = 1) -> dict:
        try:
            cookie = self.get_cookie()

            print(list_goods_item.to_dict())
            url = list_goods_item.sku_url
            # detail_data = TBCrawlDetailByBrowserService(url).run(list_goods_id=list_goods_item.id,
            #                                                      main_goods_id=list_goods_item.main_goods_id)

            # detail_data = TBCrawlDetailByBrowserApiService(url).run(list_goods_id=list_goods_item.id,
            #                                                  main_goods_id=list_goods_item.main_goods_id)

            detail_data = TBCrawlDetailByApiService.run(list_goods_item.id, list_goods_item.main_goods_id, url)

            return detail_data

        except Exception as e:
            print(f"详情页爬取出现错误: {e}")
            raise e


class TBCrawlDetailByApiService():

    @staticmethod
    def get_cookie():
        cookie = os.environ["TB_COOKIE"]
        return cookie

    @staticmethod
    def run(list_goods_id, main_goods_id, url) -> dict:
        """
        :param url: 详情页链接，请求参数不能带pisk，如:https://detail.tmall.com/item.htm?priceTId=214784ca17389833120505706e4ba5&utparam=%7B%22aplus_abtest%22%3A%2254d9df6c1b5db446e5bfa96ac926e7e8%22%7D&id=763826353685&ns=1&abbucket=10&xxc=taobaoSearch&skuId=5259963645243
        """
        cookie = TBCrawlDetailByApiService.get_cookie()

        t = str(int(time.time() * 1000))
        token = TBCrawlDetailByApiService.get_token(cookie)
        sign_params = TBCrawlDetailByApiService.get_params(url)
        sign = TBCrawlDetailByApiService.get_sign(token=token, params=sign_params, t=t)
        data = TBCrawlDetailByApiService.get_detail_info(sign, t, sign_params, cookie)
        print(data)

        # 判断是否异常，若异常则抛出，否则解析数据
        response_status = data.get('ret')[0]
        if 'RGV587_ERROR' in response_status:
            raise TBLoginError('出现滑块验证')
        elif 'FAIL_SYS_TOKEN_EXOIRED' in response_status:
            raise TBLoginError('令牌过期')

        detail_data = TBCrawlDetailByApiService.parse_response(list_goods_id, main_goods_id, data)

        print(detail_data)

        return detail_data

    @staticmethod
    def get_token(cookie) -> str:
        if isinstance(cookie, str):
            for item in cookie.split('; '):
                sub_item = item.split('=')
                key = sub_item[0]
                value = sub_item[1]
                if key == '_m_h5_tk':
                    token = value.split('_')[0]
                    return token

        elif isinstance(cookie, dict):
            return cookie['_m_h5_tk'].split("_")[0]

    @staticmethod
    def get_nonce(url_id):
        eu = url_id
        ep = 'cover_0.0.49'
        try:
            # Initialize variables
            em = 225
            ey = 221
            e_ = 78

            # Calculate 'ew'
            ew = ((em << 16) | (ey << 8) | e_) & 16777215

            # Calculate SHA256 hash
            s = hashlib.sha256((eu + ep).encode('utf-8')).hexdigest()

            # Extract the first 6 characters of the hash and convert it to an integer
            eT = int(s[:6], 16)

            # Generate the final result by XORing ew and eT
            result = (ew ^ eT ^ int(s[:6], 16))

            # Return the formatted output
            return f"{result:06x}" + s[6:]

        except Exception as e:
            print("Error in nonce generation:", e)
            return "err"

    @staticmethod
    def parse_url(url):
        """
        解析url，获取：priceTId,utparam(aplus_abtest)、id、ns、abbucket、xxc、skuId
        url = "https://detail.tmall.com/item.htm?priceTId=2100c81f17389149558923267e0bcc&utparam=%7B%22aplus_abtest%22%3A%2265d8145525a9397192dabb96eb629d30%22%7D&id=843141379031&ns=1&abbucket=18&xxc=taobaoSearch&skuId=5617801440266"

        {'priceTId': '2100c81f17389149558923267e0bcc', 'utparam': '{"aplus_abtest":"65d8145525a9397192dabb96eb629d30"}', 'id': '843141379031', 'ns': '1', 'abbucket': '18', 'xxc': 'taobaoSearch', 'skuId': '5617801440266'}

        """
        parsed_url = urlparse(url)
        params = parse_qs(parsed_url.query)
        params_dict = {key: value[0] for key, value in params.items()}
        nonce = TBCrawlDetailByApiService.get_nonce(params_dict['id'])
        params_dict['nonce'] = nonce
        print(nonce)
        print(params_dict)

        return params_dict

    @staticmethod
    def get_params(url, spm=None) -> str:

        params_dict = TBCrawlDetailByApiService.parse_url(url)
        nonce = params_dict['nonce']
        url_id = params_dict['id']
        priceTId = params_dict['priceTId']
        skuId = params_dict['skuId']
        query_params = url.replace("https://detail.tmall.com/item.htm?", "")

        aplus_abtest = json.loads(params_dict['utparam'])['aplus_abtest']
        utparam_decode = urllib.parse.quote(str(params_dict['utparam']))
        utparam = r'{{\"aplus_abtest\":\"{0}\"}}'.format(aplus_abtest)

        data = {
            "id": url_id,
            "detail_v": "3.3.2",
            "exParams": {
                "abbucket": "18",
                "id": url_id,
                "ns": "1",
                "priceTId": priceTId,
                "skuId": skuId,
                # "spm": spm,
                'utparam': utparam,

                "xxc": "taobaoSearch",
                "queryParams": f'abbucket=18&id={url_id}&ns=1&priceTId={priceTId}&skuId={skuId}&utparam={utparam_decode}&xxc=taobaoSearch',


                "domain": "https://detail.tmall.hk",
                "path_name": "/hk/item.htm",
                "pcSource": "pcTaobaoMain",
                "nonce": nonce,
                "logicVer": "cover_0.0.49"
            }
        }
        data['exParams'] = json.dumps(data['exParams']).replace('"', '\\"').replace(" ", "")
        params = f'{{"id":"{data["id"]}","detail_v":"{data["detail_v"]}","exParams":"{data["exParams"]}"}}'
        params = params.replace('\\\\\\\\"', '\\\\\\"')

        return params

    @staticmethod
    def get_sign(token, params, t):

        appkey = "12574478"
        string = f"{token}&{t}&{appkey}&" + params
        MD5 = hashlib.md5()
        MD5.update(string.encode('utf-8'))
        sign = MD5.hexdigest()
        hashlib.sha256()

        return sign

    @staticmethod
    def get_detail_info(sign, t, sign_params, cookie) -> dict:

        headers = {
            'cookie': cookie,
            'accept': 'application/json',
            'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://detail.tmall.hk',
            'priority': 'u=1, i',
            'referer': 'https://detail.tmall.hk/',
            'sec-ch-ua': '"Not)A;Brand";v="99", "Microsoft Edge";v="127", "Chromium";v="127"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-site',
            'user-agent': UserAgent().chrome
            # 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36 Edg/127.0.0.0'
        }

        params = {
            'jsv': '2.7.4',
            'appKey': '12574478',
            't': t,
            'sign': sign,
            'api': 'mtop.taobao.pcdetail.data.get',
            'v': '1.0',
            'isSec': '0',
            'ecode': '0',
            'timeout': '10000',
            'ttid': '2022@taobao_litepc_9.17.0',
            'AntiFlood': 'true',
            'AntiCreep': 'true',
            'dataType': 'json',
            'valueType': 'string',
            'type': 'json',
            'data': sign_params
        }

        response = requests.get(
            'https://h5api.m.tmall.hk/h5/mtop.taobao.pcdetail.data.get/1.0/',
            params=params,
            headers=headers,
        )
        response.raise_for_status()
        return response.json()

    @staticmethod
    def parse_response(list_goods_id, main_goods_id, data):
        detail_datasets = []
        session = db.session
        origin_main_img_url = session.query(Goods).filter(Goods.id == main_goods_id).first().main_img_url


        # 提取 detail_img_urls
        try:
            detail_img_urls = data['data']['item']['pcADescUrl']
        except:
            detail_img_urls = []
        # 提取 specifications
        params = []
        for info in data['data']['componentsVO']['extensionInfoVO']['infos']:
            if info['type'] == 'BASE_PROPS':
                for item in info['items']:
                    params.append(f"{item['title']}: {', '.join(item['text'])}")
        specifications = "\n".join(params)

        # 提取 detail_datasets
        item_id = data['data']['item']['itemId']
        sku2info = data['data']['skuCore']['sku2info']
        sku_base = data['data']['skuBase']
        skuCore = data['data']['skuCore']

        # 构建规格内容映射
        prop_mapping = {}
        for prop in sku_base['props']:
            for value in prop['values']:
                prop_mapping[f"{prop['pid']}:{value['vid']}"] = prop['name'] + ":" + value['name']

        # 构建 detail_datasets
        for sku_id, sku_info in sku2info.items():
            if sku_id == "0":
                continue  # 跳过默认的 "0" 规格
            sku_data = {
                'sku_id': sku_id,
                'specification': '',
                # 'price': sku_info['price']['priceText'],
                'main_img_url': ''
            }

            # 获取规格内容
            for sku in sku_base['skus']:
                if sku['skuId'] == sku_id:
                    sku_data['specification'] = ""
                    prop_path = sku['propPath']
                    for item in prop_path.split(';'):
                        if len(sku_data['specification']) != 0:
                            sku_data['specification'] += ";" + prop_mapping.get(item, prop_path)
                        else:
                            sku_data['specification'] = prop_mapping.get(item, prop_path)
                    break
            print(f"规格:{prop_path} {sku_data['specification']}")
            # 获取主图
            for prop in sku_base['props']:
                has_img = prop['hasImage']
                pid = prop['pid']
                if has_img == 'true':
                    for value in prop['values']:
                        if f"{pid}:{value['vid']}" in prop_path:
                            sku_data['main_img_url'] = value['image']
                            break

            retail_price = skuCore['sku2info'][sku_id]['price']['priceText']
            # 到手价
            try:
                net_price = skuCore['sku2info'][sku_id]['subPrice']['priceText']
            except:
                net_price = None
            try:
                sales = data['data']['componentsVO']['titleVO']['salesDesc'].replace("已售", "")
            except:
                sales = None

            # 计算图片相似度
            if sku_data.get('main_img_url',None):
                img_sim = FilterService.calculate_img_sim(origin_main_img_url, sku_data['main_img_url'])
            else:
                img_sim = float(0)
            # 构造sku_url https://item.taobao.com/item.htm?id=827385705470&skuId=5690038793017

            sku_data.update({
                'list_goods_id': list_goods_id,
                'platform': 'tb',
                'sku_url': f" https://item.taobao.com/item.htm?id={item_id}&skuId={sku_id}",
                "sales": sales,
                'retail_price': retail_price,
                'net_price': net_price,
                'img_sim': img_sim,

            })
            detail_datasets.append(sku_data)

        # 返回转换后的数据
        return {
            'detail_datasets': detail_datasets,
            'specifications': specifications,
            'detail_img_urls': detail_img_urls
        }

    @staticmethod
    def valite_cookie():
        """
        验证cookie是否过期
        """
        pass


class TBCrawlDetailByBrowserService():
    Browser = BrowserService()

    def __init__(self, url):
        self.url = url
        self.browser = self._init_browser()
        self.cookie = self.get_cookie()

    def _init_browser(self):
        Browser = BrowserService()
        Browser.init_browser(arguments=['--no-sandbox'], incognito=True, user_agent=UserAgent().random)

        return Browser.browser

    def run(self, list_goods_id, main_goods_id, current_retries=0):

        try:
            current_retries += 1
            self.page = self.browser.latest_tab
            self.page.get(self.url)
            self._login_check()  # 检查并设置登录状态

            origin_main_url = db.session.query(Goods).filter(Goods.id == main_goods_id).first().main_img_url
            # 获取规格和详情
            detail_datasets = self._get_product_specs(list_goods_id, origin_main_url)
            details = self._get_product_details()

            # 合并结果返回
            result = {
                'detail_datasets': detail_datasets,
                'specifications': details['params'],
                'detail_img_urls': details['images']
            }

            self.browser.quit()

        except PageDisconnectedError as e:
            error = f"详情页页面强制重定向:{str(e)}，重试次数:{current_retries}"
            print(error)
            # self.browser.quit()
            raise ElementNotFoundError(error)

        except ElementNotFoundError as e:
            error = f"详情页元素未找到:{str(e)}，重试次数:{current_retries}"
            print(error)
            # self.browser.quit()
            raise ElementNotFoundError(error)

        except Exception as e:
            error = f"详情页采集异常:{str(e)}，重试次数:{current_retries}"
            print(error)
            if current_retries == 3:
                self.browser.quit()
                raise Exception(error)
            else:
                return self.run(list_goods_id, main_goods_id, current_retries)

        return result

    def _get_product_details(self):
        """获取商品的详细参数和图片链接"""
        self.page.run_js("window.scrollTo(0, document.body.scrollHeight);")
        params = self.page.ele((By.XPATH, '//div[@class="tableWrapper--APDk75pt"]')).text
        try:
            imgs = self.page.eles((By.XPATH, '//div[@class="descV8-container"]/div[@class="descV8-singleImage"]/img'))
            img_urls = [img.attr('data-src') for img in imgs if "https" in img.attr('data-src')]
        except:
            imgs = self.page.eles(((By.XPATH, '//div[@class="descV8-richtext"]/p/img')))
            img_urls = [img.attr('src') for img in imgs if "https" in img.attr('src')]

        print(f"获取详情图元素个数: {len(imgs)}")

        return {
            'params': params,
            'images': img_urls
        }

    def _get_product_specs(self, list_goods_id, origin_main_img_url):
        """获取商品规格及相关信息"""
        specs_data = []
        std_ele = self.page.eles((By.XPATH, "//div[contains(@class, 'valueItem--GzWd2LsV')]"))
        print("获取到规格个数:", len(std_ele))

        for idx, item in enumerate(std_ele, start=1):
            specification = item.ele((By.XPATH, '//span')).attr('title')
            specification = re.sub(r'【.*?】', '', specification).strip()

            # 点击
            if len(std_ele) > 1 and idx > 1:
                btn_status = item.attr('class')
                print("点击规格:", specification, btn_status)
                if 'disabled' not in btn_status:
                    item.click()
                    time.sleep(1)
                    self.page.wait.eles_loaded((By.XPATH, '//div[@class="mainPicWrap--Ns5WQiHr"]'))

            # price = self.page.ele((By.XPATH, '//div[@class="priceWrap--fkPdkKxR"]')).text

            # 到手价
            net_price = self.page.ele((By.XPATH, '//div[@class="highlightPrice--OOP9oDP8"]/span[last()]')).text

            # 零售价
            try:
                retail_price = self.page.ele((By.XPATH, '//div[@class="subPrice--PpThOLBO"]/span[last()]')).text
            except:
                retail_price = net_price
            try:
                sales = self.page.ele((By.XPATH, '//div[@class="salesDesc--uG0VbTiu"]')).text
            except Exception as e:
                sales = None

            sku_url = self.page.url
            match = re.search(r"skuId=(\d+)", sku_url)
            print("sku_url", sku_url)
            if match:
                sku_id = match.group(1)  # 输出提取的 skuI
            try:
                main_img_url = self.page.ele((By.XPATH, '//div[@class="mainPicWrap--Ns5WQiHr"]/img')).attr('src')
            except:
                main_img_url = self.page.ele((By.XPATH, '//ul[@class="thumbnails--v976to2t"]//li[1]/img')).attr('src')

            img_sim = FilterService.calculate_img_sim(origin_main_img_url, main_img_url)
            specs_data.append({
                'list_goods_id': list_goods_id,
                'main_img_url': main_img_url,
                'specification': specification,
                'sales': sales,
                'platform': 'tb',

                'sku_id': sku_id,
                'sku_url': sku_url,

                'retail_price': retail_price,
                'net_price': net_price,
                'img_sim': img_sim,

                # 'price': price,
            })

        return specs_data

    def get_cookie(self):
        # todo： 从数据库中读取cookie
        cookie = os.environ["TB_COOKIE"]
        return cookie

    def sleep_time(self):
        return random.uniform(1, 5)

    def _login_check(self):

        """检查登录状态，如果未登录则设置 cookies"""
        login_ele_text = self.page.ele((By.CSS_SELECTOR, "span.title--RJei4oRb")).text
        login_ele1 = self.page.ele((By.XPATH, '//div[@class="bottom-bar-tmpl-right-receiveBtn"]'))
        login_ele2 = self.page.ele((By.XPATH, '//span[@class="loginBtn--f4k5pYM4"]'))

        if '登录' in login_ele_text or login_ele2 or login_ele1:
            print("正在添加cookie")
            self.page.set.cookies(self.cookie)
            self.page.refresh()
        # 关闭网络拥堵窗口

        # 二次判断
        login_ele = self.page.ele((By.XPATH, '//div[@class="bottom-bar-tmpl-right-receiveBtn"]'))
        if login_ele:
            print("登陆失败，尝试重试")
            self.page.set.cookies(self.cookie)
            self.page.refresh()
        else:
            print("登录成功")


class TBCrawlDetailByBrowserApiService():
    """
    使用浏览器监听接口，用浏览器解决登录失败问题
    todo：待优化
    """

    def __init__(self):

        # 先获取cookie再初始化浏览器和标签
        # self.cookie = self.get_cookie()
        self.cookie = json.loads(os.getenv("TB_BROWSER_COOKIES_JSON") or "[]")

        self.browser = self.__init_browser()
        self.page = self._init_page()

    def __init_browser(self):
        # todo： 监听每个浏览器端口的状态
        Browser = BrowserService()
        Browser.init_browser(arguments=[],incognito=True, post=5555)

        return Browser.browser

    def _init_page(self):

        print('--- 检验cookie ---')
        # todo：从数据库抽取有效cookie，登录检验是否有效

        self.browser.set.cookies(self.cookie)
        print(self.browser.cookies())
        print('---开始登录---')
        page = self.browser.latest_tab
        page.get('https://www.taobao.com/')
        page.wait.load_start()
        judge = self._login_check(page)

        if judge is False:
            page.get('https://login.taobao.com/')
            page.wait.url_change('https://i.taobao.com/my_itaobao', timeout=1800)

            if 'i.taobao.com/my_itaobao' in page.url:
                print("---登录成功---")

        self.cookie = page.cookies()

        print(f"当前cookie：{self.cookie}")

        return page

    def run(self, url, current_retries=0):

        try:
            if current_retries ==4 :
                raise Exception('重试次数已达3次')
            current_retries += 1
            self.tab = self.browser.new_tab()
            self.tab.listen.start('mtop.taobao.pcdetail.data.get')
            self.tab.get(url)

            self.tab.wait.load_start()
            # todo:判断验证码滑块

            if '很抱歉，您查看的宝贝不存在，可能已下架或者被转移' in self.tab.html or 'noitem' in self.tab.url:
                raise  TBGoodsNotFoundError('很抱歉，您查看的宝贝不存在，可能已下架或者被转移')

            if 'error' in self.tab.url:
                raise PageDisconnectedError('重定向至天猫页面')

            # todo： 模拟人为鼠标操作
            done = False
            idx = 0
            for packet in self.tab.listen.steps(count=10,timeout=240):
                print(packet.url)  # 打印数据包url
                response = packet.response.body
                # print(response)
                # print(packet.response.raw_body)
                # print(type(response))

                if isinstance(response, str) and 'skuCore' in response:
                    done = True

                elif isinstance(response, dict):
                    done = bool('skuCore' in json.dumps(response))

                if done:
                    print("监听成功")
                    break

            if isinstance(response, str):
                # 先进行 map 替换的处理
                def clean_map(data_str):
                    return re.sub(r'"map":\s*"{.*?}",', '"map": "{}",', data_str)

                response = response.replace(r'\"', "").replace('""false""', r'"\"false\""')
                response = clean_map(response)
                # 如果包含 'mtopjsonppcdetail'，则匹配特定模式
                if 'mtopjsonppcdetail' in response:
                    pattern = r'^ mtopjsonppcdetail(1|2)\((\{.*\})\)$'  # 去除不必要的空格
                    match = re.match(pattern, response)

                    if match:
                        dict_str = match.group(2)  # 提取括号内的字典部分
                        # print("字典字符串:", dict_str)
                    else:
                        print("未匹配到有效内容")
                        return  # 如果不匹配，提前返回
                else:
                    # 如果没有 'mtopjsonppcdetail'，假设 response 本身是字典内容
                    dict_str = response

                # 对字典字符串进行 map 替换和转换为字典
                dict_str = clean_map(dict_str)

                try:
                    result_dict = json.loads(dict_str)
                    print("转换后的字典:", result_dict)
                except (ValueError, SyntaxError) as e:
                    print("无法转换为字典:", e)
            else:
                result_dict = response
            # 判断是否异常，若异常则抛出，否则解析数据
            response_status = result_dict.get('ret')[0]

            if 'RGV587_ERROR' in response_status:
                raise TBLoginError('出现滑块验证')
            elif 'FAIL_SYS_TOKEN_EXOIRED' in response_status:
                raise TBLoginError('令牌过期')

            time.sleep(random.uniform(5,10))
            # todo:slide operation

            self.tab.close()
            print("关闭当前标签页")

            return result_dict

        except TBGoodsNotFoundError as e:
            self.tab.close()
            print(e)
            raise TBGoodsNotFoundError(e)

        except PageDisconnectedError as e:
            # 会出现验证码滑块
            # 判断是否有滑块

            error = f"详情页页面强制重定向:{str(e)}，重试次数:{current_retries}"
            print(error)

            # 直接重新登陆
            self.tab.get('https://login.taobao.com/')
            self.tab.wait.url_change('https://i.taobao.com/my_itaobao', timeout=1800)

            if 'i.taobao.com/my_itaobao' in self.tab.url:
                print("---登录成功---")

            self.cookie = self.tab.cookies()

            return self.run(url,current_retries)

        except ElementNotFoundError as e:
            error = f"详情页元素未找到:{str(e)}，重试次数:{current_retries}"
            print(error)
            self.tab.close()
            raise ElementNotFoundError(error)

        except Exception as e:
            error = f"详情页采集异常:{str(e)}，重试次数:{current_retries}"
            print(e)
            self.tab.close()
            raise Exception(error)
            # if current_retries == 3:
            #     self.browser.quit()
            #     raise Exception(error)
            # else:
            #
            #     return self.run(list_goods_id, main_goods_id, current_retries)

    @staticmethod
    def parse_response(list_goods_id, main_goods_id, data):
        error = ""
        detail_datasets = []
        session = db.session
        origin_main_img_url = session.query(Goods).filter(Goods.id == main_goods_id).first().main_img_url

        # 提取 detail_img_urls
        try:
            detail_img_urls = data['data']['item']['pcADescUrl']
        except:
            detail_img_urls = []
        # 提取 specifications
        params = []
        for info in data['data']['componentsVO']['extensionInfoVO']['infos']:
            if info['type'] == 'BASE_PROPS':
                for item in info['items']:
                    params.append(f"{item['title']}: {', '.join(item['text'])}")
        specifications = "\n".join(params)

        # 提取 detail_datasets
        item_id = data['data']['item']['itemId']
        sku2info = data['data']['skuCore']['sku2info']
        sku_base = data['data']['skuBase']
        skuCore = data['data']['skuCore']

        # 构建规格内容映射
        prop_mapping = {}
        for prop in sku_base['props']:
            for value in prop['values']:
                prop_mapping[f"{prop['pid']}:{value['vid']}"] = prop['name'] + ":" + value['name']

        # 构建 detail_datasets
        for sku_id, sku_info in sku2info.items():
            if sku_id == "0":
                continue  # 跳过默认的 "0" 规格
            sku_data = {
                'sku_id': sku_id,
                'specification': '',
                # 'price': sku_info['price']['priceText'],
                'main_img_url': ''
            }

            # 获取规格内容
            for sku in sku_base['skus']:
                if sku['skuId'] == sku_id:
                    sku_data['specification'] = ""
                    prop_path = sku['propPath']
                    for item in prop_path.split(';'):
                        if len(sku_data['specification']) != 0:
                            sku_data['specification'] += ";" + prop_mapping.get(item, prop_path)
                        else:
                            sku_data['specification'] = prop_mapping.get(item, prop_path)
                    break
            print(f"规格:{prop_path} {sku_data['specification']}")
            # 获取主图
            for prop in sku_base['props']:
                has_img = prop['hasImage']
                pid = prop['pid']
                if has_img == 'true':
                    for value in prop['values']:
                        if f"{pid}:{value['vid']}" in prop_path:
                            sku_data['main_img_url'] = value['image']
                            break

            retail_price = skuCore['sku2info'][sku_id]['price']['priceText']
            # 到手价
            try:
                net_price = skuCore['sku2info'][sku_id]['subPrice']['priceText']
            except:
                net_price = None

            print(retail_price,net_price)

            if retail_price and '?' in retail_price:
                error += f'retail_price:{retail_price} '
                retail_price = None

            if net_price and "?" in net_price:
                net_price = None
                error += f'net_price:{net_price}'

            try:
                sales = data['data']['componentsVO']['titleVO']['salesDesc'].replace("已售", "")
            except:
                sales = None

            # 计算图片相似度
            if sku_data.get('main_img_url', None):
                img_sim = FilterService.calculate_img_sim(origin_main_img_url, sku_data['main_img_url'])
            else:
                img_sim = float(0)
            # 构造sku_url https://item.taobao.com/item.htm?id=827385705470&skuId=5690038793017

            sku_data.update({
                'list_goods_id': list_goods_id,
                'platform': 'tb',
                'sku_url': f" https://item.taobao.com/item.htm?id={item_id}&skuId={sku_id}",
                "sales": sales,
                'retail_price': retail_price,
                'net_price': net_price,
                'img_sim': img_sim,
                'error':error

            })
            detail_datasets.append(sku_data)

        # 返回转换后的数据
        return {
            'detail_datasets': detail_datasets,
            'specifications': specifications,
            'detail_img_urls': detail_img_urls
        }

    def get_cookie(self):
        # todo： 从数据库中读取cookie
        cookie = os.environ["TB_COOKIE"]
        return cookie

    def sleep_time(self):
        return random.uniform(1, 5)

    def _login_check(self, page):
        print("---开始检查登录状态---")
        if 'error' in page.url:
            return False

        login_ele = page.ele((By.XPATH,'//div[@class="login-guide-title"]'))
        if '登录' in login_ele.text:
            return False

        # todo:判断是否出现滑动弹窗
        slide_ele = page.ele((By.XPATH, "//div[@class='content-inside']//div[@class='warnning-text']"))
        if slide_ele:
            if '滑块' in slide_ele.text:
                print('---检测到验证滑块---')
                # page.set.cookies(self.cookie)
                # page.refresh()
                page.wait.ele_deleted(slide_ele)
                print('---处理验证滑块完毕---')
                self.cookie = page.cookies()
                print("--- 更新cookie ---")
                pprint(self.cookie)
        # 二次判断
        login_ele = page.ele((By.XPATH, '//div[@class="bottom-bar-tmpl-right-receiveBtn"]'))
        if login_ele:
            return False
        #     print("登陆失败，尝试重试")
        #     self.page.set.cookies(self.cookie)
        #     self.page.refresh()
        # else:
        #     print("登录成功")
        return True

        print("---登录状态检查完毕---")


if __name__ == '__main__':
    url = 'https://detail.tmall.com/item.htm?priceTId=2100c82117389360607725821e0939&utparam=%7B%22aplus_abtest%22%3A%22656de643d060ce10b90c1d1701248730%22%7D&id=843141379031&ns=1&abbucket=18&xxc=taobaoSearch&skuId=5617801440266'

    # TBCrawlDetailByBrowserService(url).run()

    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy import Table, MetaData
    import traceback

    sql_url = os.environ["DATABASE_URL"]
    engine = create_engine(sql_url)
    Session = sessionmaker(bind=engine)
    session = Session()
    # 通过元数据获取表
    metadata = MetaData()
    goods = Table('goods', metadata, autoload_with=engine)
    goods_id_items = session.query(goods).order_by(Goods.created_at,
                                                   Goods.tb_task_status == CrawlStatus.FINISHED.value).limit(
        2).all()

    service = TBCrawlDetailByBrowserApiService()
    for goods_item in goods_id_items:
        list_goods_items = session.query(TBDatasets).filter(
            TBDatasets.main_goods_id == goods_item.id,
            TBDatasets.is_match == True,
            TBDatasets.shop_type == ShopType.OFFCIAL.value,
            TBDatasets.detail_task_status == CrawlStatus.WAITING.value

            # TBDatasets.detail_task_status != CrawlStatus.FINISHED.value
        ).order_by(TBDatasets.lowest_price.asc()).all()
        print(f"当前主商品id：{goods_item.id}，有效列表商品:{len(list_goods_items)}")

        for idx, list_goods_item in enumerate(list_goods_items, start=1):
            try:
                start_time = time.time()
                print(f"{idx} 列表商品id:{list_goods_item.id}")
                print(list_goods_item.title)
                print(list_goods_item.sku_url)

                list_goods_item.detail_task_status = CrawlStatus.CRAWLING.value
                session.add(list_goods_item)
                session.commit()

                url = list_goods_item.sku_url
                result = service.run(url=url)
                print("---格式化记录---")
                detail_data = TBCrawlDetailByApiService.parse_response(list_goods_item.id,
                                                                       list_goods_item.main_goods_id, result)
                cost_time = time.time() - start_time
                print(detail_data)
                list_goods_item.detail_img_urls = detail_data['detail_img_urls']
                list_goods_item.specifications = detail_data['specifications']

                session.add(list_goods_item)
                session.commit()

                try:
                    datasets = detail_data['detail_datasets']
                    start_time = time.time()
                    for data in datasets:
                        # 查找是否已经存在相同 sku_id 的记录
                        existing_record = session.query(DetailDatasets).filter_by(platform='tb',
                                                                                  sku_id=data['sku_id']).first()

                        if existing_record:
                            # 如果存在相同的 sku_id，进行更新操作
                            for key, value in data.items():
                                setattr(existing_record, key, value)
                        else:
                            # 如果不存在相同的 sku_id，插入新的记录
                            new_record = DetailDatasets(**data)
                            session.add(new_record)

                    # 提交所有更改
                    session.commit()

                    print(f"添加 {len(datasets)} 条记录到表 detail_datasets, 耗时:{time.time() - start_time}")

                except Exception as e:
                    print(f"DatabaseService.write_detail_datasets error: {e}")

                print(f"当前爬取第{idx}个，任务: {list_goods_item.id} 淘宝详情页采集成功 耗时:{cost_time}")

                time.sleep(random.uniform(10, 25))

            except Exception as e:
                traceback.print_exc()
                print(f"当前爬取第{idx}个，任务: {list_goods_item.id} 淘宝详情页采集失败 错误:{e}")
                list_goods_item.detail_task_status = CrawlStatus.FAILED.value
                session.add(list_goods_item)
                session.commit()
                continue

    # TBCrawlDetailByApiService.run(url)
