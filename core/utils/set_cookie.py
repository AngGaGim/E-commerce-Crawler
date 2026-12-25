import logging


def set_cookie(browser, cookie, domain):
    """
    设置 cookie
    :param browser: 浏览器
    :param cookie: cookie
    :param domain: 域名
    :return:
    """
    cookies_list = []
    for cookie in cookie.split(';'):
        try:
            name = cookie.split('=')[0].strip()
            value = cookie.split('=')[1].strip()
            cookies_list.append({
                "name": name,
                "value": value,
                "domain": domain
            })
        except Exception as e:
            # 淘宝会报错，但是不影响功能
            logging.error(f"设置 cookie 时发生错误：{e}")
    browser.set.cookies(cookies_list)