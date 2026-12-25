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
        specs = self._get_product_specs()
        details = self._get_product_details()

        # 合并结果返回
        result = {
            'detail_datasets': specs,
            'specifications': details['params'],
            'detail_img_urls': details['images']
        }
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

    def _get_product_specs(self):
        """获取商品规格及相关信息"""
        specs_data = []
        std_ele = self.page.eles((By.XPATH, "//div[contains(@class, 'valueItem--GzWd2LsV')]"))
        print("获取到规格:", len(std_ele))

        for item in std_ele:
            specification = item.ele((By.XPATH, '//span')).attr('title')
            specification = re.sub(r'【.*?】', '', specification).strip()
            # 点击
            if len(std_ele)>1:
                item.click()
            price = self.page.ele((By.XPATH, '//div[@class="priceWrap--fkPdkKxR"]')).text
            net_price = self.page.ele((By.XPATH, '//div[@class="highlightPrice--OOP9oDP8"]/span[3]')).text
            retail_price = self.page.ele((By.XPATH, '//div[@class="subPrice--PpThOLBO"]/span[3]')).text
            sales = self.page.ele((By.XPATH, '//div[@class="salesDesc--uG0VbTiu"]')).text.replace("\n", "").replace("·", "")
            sku_url = self.page.url
            main_img_url =self.page.ele((By.XPATH,'//div[@class="mainPicWrap--Ns5WQiHr"]/img')).attr('src')

            specs_data.append({
                'specification': specification,
                'price': price,
                'net_price': net_price,
                'retail_price': retail_price,
                'sales': sales,
                'sku_url': sku_url,
                'main_img_url':main_img_url
            })

        return specs_data

    def _get_product_details(self):
        """获取商品的详细参数和图片链接"""
        params = self.page.ele((By.XPATH, '//div[@class="tableWrapper--APDk75pt"]')).text
        imgs = self.page.eles((By.XPATH, '//div[@class="descV8-container"]/div[@class="descV8-singleImage"]/img'))
        img_urls = [img.attr('data-src') for img in imgs if "https" in img.attr('data-src')]

        return {
            'params': params,
            'images': img_urls
        }



def stress_test(url, cookie, times=100):
    """进行压力测试，连续抓取指定次数"""
    for i in range(times):
        try:
            print(f"开始第 {i+1} 次抓取...")

            # 记录抓取开始时间
            start_time = time.time()

            scraper = ProductScraper(url, cookie)
            product_data = scraper.run()

            # 记录抓取结束时间
            end_time = time.time()

            # 计算并输出耗时
            elapsed_time = end_time - start_time
            print(f"抓取结果 ({i+1}): {product_data}")
            print(f"第 {i+1} 次抓取耗时: {elapsed_time:.2f}秒")

            # 每次请求之间添加随机延时，模拟真实用户行为
            time.sleep(random.uniform(2, 5))  # 在2到5秒之间随机等待

        except Exception as e:
            scraper.page.quit()
            print(f"第 {i+1} 次抓取失败，错误: {str(e)}")

if __name__ == "__main__":
    url = 'https://detail.tmall.com/item.htm?priceTId=2100c82117389360607725821e0939&utparam=%7B%22aplus_abtest%22%3A%22656de643d060ce10b90c1d1701248730%22%7D&id=843141379031&ns=1&abbucket=18&xxc=taobaoSearch&skuId=5617801440266'
    cookie = os.environ["TB_COOKIE"]
        
    # 单次测试
    # start_time = time.time()
    # scraper = ProductScraper(url, cookie)
    # product_data = scraper.run()
    # print("耗时:",time.time()-start_time)
    # print("抓取结果:", product_data)

    # 压力测试
    stress_test(url, cookie, times=100)


