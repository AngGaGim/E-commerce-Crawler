import os
import re
import time

import requests
from lxml import html

from core.utils.create_browser import create_browser


class JinDongDetailService(object):
    def __init__(self):
        pass

    def get_jd_detail(self, url):
        """
        获取京东详情价格
        @param url: 商品详情页链接
        @return: 返回价格
        """
        cookie_jd = os.environ["JD_COOKIE"]
        cookie_tb = os.environ["TB_COOKIE"]
        # 创建浏览器
        browser = create_browser(cookie_tb, cookie_jd)
        jd_tab = browser.get_tab(1)
        jd_tab.get(url)
        price = jd_tab.ele("tag:span@@class=price").text
        p_price = re.search(r'￥(\d+\.\d{2})', jd_tab.ele("tag:span@@class=p-price jdPrice").text).group(1)
        print(price, p_price)

        time.sleep(2000000)

if __name__ == '__main__':
    J = JinDongDetailService()
    J.get_jd_detail("https://item.jd.com/10032146623068.html")