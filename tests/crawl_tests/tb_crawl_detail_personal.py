import os
import time

from DrissionPage.common import By
from DrissionPage import ChromiumPage, ChromiumOptions
import re
import random
from fake_useragent import UserAgent



def sleep_time():
    return random.uniform(1, 5)



class ProductScraper:
    def __init__(self, url, cookie):
        self.url = url
        self.cookie = cookie
        self.page = self._init_page()


    def run(self):
        """主函数，执行抓取流程"""
        self._login_check()  # 检查并设置登录状态

        # 获取规格和详情
        detail_datasets = self._get_product_specs()
        details = self._get_product_details()
        # 合并结果返回
        result = {
            'detail_datasets': detail_datasets,
            'specifications': details['params'],
            'detail_img_urls': details['images']
        }
        print(result)
        self.page.quit()

        return result
    def _init_page(self):
        """初始化页面，设置浏览器选项并打开 URL"""
        co = ChromiumOptions()
        co.incognito(True)  # 使用隐身模式
        co.auto_port()  # 自动设置端口
        co.set_argument(UserAgent().random)  # 设置随机用户代理

        page = ChromiumPage(co)
        page.get(self.url)
        return page

    def _login_check(self):
        """检查登录状态，如果未登录则设置 cookies"""
        login_ele_text = self.page.ele((By.CSS_SELECTOR, "span.title--RJei4oRb")).text
        login_ele1 = self.page.ele((By.XPATH, '//div[@class="bottom-bar-tmpl-right-receiveBtn"]'))
        login_ele2 = self.page.ele((By.XPATH, '//span[@class="loginBtn--f4k5pYM4"]'))

        if '登录' in login_ele_text or login_ele2 or login_ele1:
            print("正在添加cookie")
            self.page.set.cookies(self.cookie)
            self.page.refresh()

        # 二次判断
        login_ele = self.page.ele((By.XPATH, '//div[@class="bottom-bar-tmpl-right-receiveBtn"]'))
        if login_ele:
            print("cookie失效")
            self.page.set.cookies(self.cookie)
            self.page.refresh()
        else:
            print("登录成功")

        # if 'x5secdata' in self.page.url:
        #     print("出现验证滑块")
        #     self.page.set.cookies(self.cookie)
        #     self.page.refresh()

    def _get_product_specs(self):
        """获取商品规格及相关信息"""

        specs_data = []
        std_ele = self.page.eles((By.XPATH, "//div[contains(@class, 'valueItem--GzWd2LsV')]"))
        print("获取到规格个数:", len(std_ele))

        for idx,item in enumerate(std_ele,start=1):
            specification = item.ele((By.XPATH, '//span')).attr('title')
            specification = re.sub(r'【.*?】', '', specification).strip()

            # 点击
            if len(std_ele)>1 and idx>1:
                btn_status = item.attr('class')
                print(btn_status)
                print("点击规格:", specification,btn_status)
                if 'disabled' not in btn_status:
                    item.click()
                    time.sleep(1)
                    self.page.wait.eles_loaded((By.XPATH,'//div[@class="mainPicWrap--Ns5WQiHr"]'))

            price = self.page.ele((By.XPATH, '//div[@class="priceWrap--fkPdkKxR"]')).text
            net_price = self.page.ele((By.XPATH, '//div[@class="highlightPrice--OOP9oDP8"]/span[3]')).text
            retail_price = self.page.ele((By.XPATH, '//div[@class="subPrice--PpThOLBO"]/span[3]')).text
            try:
                sales = self.page.ele((By.XPATH, '//div[@class="salesDesc--uG0VbTiu"]')).text.replace("\n", "").replace("·", "")
            except:
                sales = None
            sku_url = self.page.url
            try:
                main_img_url = self.page.ele((By.XPATH, '//div[@class="mainPicWrap--Ns5WQiHr"]/img')).attr('src')
            except:
                self.page.actions.move_to((By.XPATH,'//div[@class="mainPicWrap--Ns5WQiHr"]'))
                main_img_url = self.page.ele((By.XPATH, '//div[@class="mainPicWrap--Ns5WQiHr"]/img')).attr('src')

            specs_data.append({
                'specification': specification,
                'price': price,
                'net_price': net_price,
                'retail_price': retail_price,
                'sales': sales,
                'sku_url': sku_url,
                'main_img_url':main_img_url
            })

        # self.page.run_js("window.scrollTo(0, document.body.scrollHeight);")
        # time.sleep(2)
        #
        # params = self.page.ele((By.XPATH, '//div[@class="tableWrapper--APDk75pt"]')).text
        # try:
        #     imgs = self.page.eles((By.XPATH, '//div[@class="descV8-container"]/div[@class="descV8-singleImage"]/img'))
        #     img_urls = [img.attr('data-src') for img in imgs if "https" in img.attr('data-src')]
        # except:
        #     imgs = self.page.eles(((By.XPATH,'//div[@class="descV8-richtext"]/p/img')))
        #     img_urls = [img.attr('src') for img in imgs if "https" in img.attr('src')]

        # print(f"获取详情图片数:{len(imgs)} {type(imgs)}")
        # print(img_urls)
        return specs_data

    def _get_product_details(self):
        """获取商品的详细参数和图片链接"""
        self.page.run_js("window.scrollTo(0, document.body.scrollHeight);")
        params = self.page.ele((By.XPATH, '//div[@class="tableWrapper--APDk75pt"]')).text
        try:
            imgs = self.page.eles((By.XPATH, '//div[@class="descV8-container"]/div[@class="descV8-singleImage"]/img'))
            img_urls = [img.attr('data-src') for img in imgs if "https" in img.attr('data-src')]
        except:
            imgs = self.page.eles(((By.XPATH,'//div[@class="descV8-richtext"]/p/img')))
            img_urls = [img.attr('src') for img in imgs if "https" in img.attr('src')]

        return {
            'params': params,
            'images': img_urls
        }





if __name__ == "__main__":

    url = 'https://item.taobao.com/item.htm?priceTId=214784ca17389831302581011e4ba5&utparam=%7B%22aplus_abtest%22%3A%22127523a29633a81e26a3f6c12a6761a9%22%7D&id=849337517029&ns=1&abbucket=10&xxc=taobaoSearch&skuId=5805464826364'

    url = 'https://detail.tmall.com/item.htm?priceTId=214784ca17389831302581011e4ba5&utparam=%7B%22aplus_abtest%22%3A%223ced00f93fa10088f11b521948997517%22%7D&id=862561534586&ns=1&abbucket=10&xxc=taobaoSearch&skuId=5850444682459'
    url = 'https://detail.tmall.hk/hk/item.htm?abbucket=10&id=602993409931&ns=1&priceTId=214784ca17389834384271325e4ba5&utparam=%7B%22aplus_abtest%22%3A%222dbbf6620552d290a35baa3aba3fb9f5%22%7D&xxc=taobaoSearch'
    url ='https://detail.tmall/hk/item.htm?abbucket=10&id=602993409931&ns=1&priceTId=214784ca17389834384271325e4ba5&utparam=%7B%22aplus_abtest%22%3A%222dbbf6620552d290a35baa3aba3fb9f5%22%7D&xxc=taobaoSearch'
    url = 'https://detail.tmall.com/item.htm?priceTId=214784ca17389834384271325e4ba5&utparam=%7B%22aplus_abtest%22%3A%226cbe44c8f9bbf2df11b9d39beb866d5a%22%7D&id=864348082552&ns=1&abbucket=10&xxc=taobaoSearch&skuId=5687603032369'
    cookie = os.environ["TB_COOKIE"]
    # 单次测试
    start_time = time.time()
    scraper = ProductScraper(url, cookie)
    product_data = scraper.run()
    print("耗时:",time.time()-start_time)
    print("抓取结果:", product_data)



