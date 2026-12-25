from DrissionPage._configs.chromium_options import ChromiumOptions
from DrissionPage._pages.chromium_page import ChromiumPage

from core.utils.set_cookie import set_cookie


def create_browser(cookie_jd: str, cookie_tb: str):
    """
    创建一个浏览器
    :param cookie_tb: 京东
    :param cookie_jd: 淘宝
    :return:
    """
    co = ChromiumOptions()
    co.set_user_agent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    co.set_argument('--no-sandbox')
    # co.set_proxy('http://120.25.1.15:7890')
    browser = ChromiumPage(co)
    set_cookie(browser, cookie_jd, ".jd.com")
    set_cookie(browser, cookie_tb, ".taobao.com")

    return browser