from DrissionPage import ChromiumPage, ChromiumOptions, WebPage

from typing import List, Optional


class BrowserService():

    def __init__(self, ):
        pass

    def init_browser(self,arguments: Optional[List[str]] = None, **kwargs):
        co = ChromiumOptions()
        user_agent = kwargs.get('user_agent',
                                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
        headless = kwargs.get('headless', False)
        incognito = kwargs.get('incognito', True)


        port = kwargs.get('port', None)
        if port:
            co.set_local_port(port)
        else:
            co.auto_port()

        # 设置user-agent
        co.set_argument(user_agent)

        # 添加其他参数
        for arg in arguments:
            co.set_argument(arg)

        # 设置无头模型
        co.headless(headless)
        co.incognito(incognito)

        # self.browser = ChromiumPage(co)
        self.browser = WebPage(chromium_options=co)


# Browser = BrowserService()
# Browser.init_browser(arguments=['--no-sandbox'],incognito=True)
# b = Browser.browser

