import os
import hashlib
import urllib

import requests
import json
from urllib.parse import urlparse,parse_qs
import time
import random

from fake_useragent import UserAgent

class GetDetailInfo:

    def __init__(self):
        cookie = ""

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
        nonce = GetDetailInfo.get_nonce(params_dict['id'])
        params_dict['nonce'] = nonce
        print(nonce)
        print(params_dict)

        return params_dict


    @staticmethod
    def get_params(url,spm=None):

        params_dict = GetDetailInfo.parse_url(url)
        nonce = params_dict['nonce']
        url_id = params_dict['id']
        priceTId = params_dict['priceTId']
        skuId = params_dict['skuId']
        query_params = url.replace("https://detail.tmall.com/item.htm?","")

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
    def get_sign(token,params,t=None):
        if t is None:
            t = int(time.time() * 1000)

        appkey = "12574478"
        string = f"{token}&{t}&{appkey}&" + params
        MD5 = hashlib.md5()
        MD5.update(string.encode('utf-8'))
        sign = MD5.hexdigest()
        hashlib.sha256()

        return sign

    @staticmethod
    def get_detail_info(sign,t,sign_params,cookie=None):


        headers = {
            'cookie':cookie,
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
            'user-agent':UserAgent().random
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
            'data':sign_params
        }

        response = requests.get(
            'https://h5api.m.tmall.hk/h5/mtop.taobao.pcdetail.data.get/1.0/',
            params=params,
            # cookies=cookies,
            headers=headers,
        )
        response.raise_for_status()
        return response.json()

if __name__ == '__main__':

    service = GetDetailInfo()

    # 测试

    # spm = "a21n57.imgsearch.item.2.d53f523cZMS3Bb"

    # t='1738936087600'
    # sign_params = service.get_params(url,spm)
    # print(sign_params)

    #

    # print(sign)
    # data = service.get_detail_info(sign,t,sign_params)
    # print(data)


    # 动态测试2025.2.7
    # t= str(int(time.time()*1000))


    # sign_params = service.get_params(url, "")
    # sign = service.get_sign(token, sign_params, t=t)
    # data = service.get_detail_info(sign,t,sign_params)
    # print(data)

    # 动态测试2.8
    t = str(int(time.time()*1000))
    # t= '1738996595285'
    token = os.environ["TB_TOKEN"]
    ## 天猫国际店铺测试
    url = 'https://detail.tmall.com/item.htm?priceTId=2100c82117389360607725821e0939&utparam=%7B%22aplus_abtest%22%3A%22656de643d060ce10b90c1d1701248730%22%7D&id=843141379031&ns=1&abbucket=18&xxc=taobaoSearch&skuId=5617801440266'
    url = 'https://detail.tmall.com/item.htm?priceTId=2100c82e17389965322263621e0c02&utparam=%7B%22aplus_abtest%22%3A%22add0bf8ee5275ebe573d6e8538209576%22%7D&id=843141379031&ns=1&abbucket=14&xxc=taobaoSearch&skuId=5617801440266'
    # 天猫旗舰店测试
    url = 'https://detail.tmall.com/item.htm?priceTId=2100c82017389976553762103e091b&utparam=%7B%22aplus_abtest%22%3A%2258f68575a4ad01886a81ab6c44b5fe98%22%7D&id=611333793107&ns=1&abbucket=14&xxc=taobaoSearch&skuId=4644805111906'

    # 个人店铺测试 缺少业务参数id


    cookie = os.environ["TB_COOKIE"]
    cookie = os.environ["TB_COOKIE"]
    sign_params = service.get_params(url, "")
    sign = service.get_sign(token, sign_params, t=t)
    print(sign)
    for i in range(100):
        try:
            print(f"当前爬取第{i}条")
            data = service.get_detail_info(sign,t,sign_params,cookie)
            time.sleep(random.uniform(2, 5))
            print(data)
        except Exception as e:

            print(e)


#https://www.52pojie.cn/thread-1582438-1-1.html
# http://www.imxiangyang.com/archives/137 token 延长方法