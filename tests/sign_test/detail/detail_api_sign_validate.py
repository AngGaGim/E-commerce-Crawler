import os

'''
详情页的sign来自v1.0
验证详情页的sign


url =https://detail.tmall.hk/hk/item.htm?abbucket=18&id=656459068807&ns=1&pisk=gOMjEEXUGZbXK78iZqxzR6v_K92_M3JFlGZtxcBVX-eYWbin5r-Mi-l75437kt-Di5Uso-FigPz45RiiR38eLpommR2v8eJFRZZXSJqAMRQawzE3CopXUQ-xmR295gW9TpimJeI2x1ET23ZablEtWSURykz8XOBtWzF8vk7YBVe9V7E0bNCYWtpJelaR6sETWTp8jk7OWRBvV0UufPeTBVe-Zi87qIaxcnNqjLI5jCq_POBtFuLgJmscdokTcJaIDxtWVhqbGynYyeAVEQV-j5MGjONsDX0gvqQv5PDS2xhKJU54kXZsYfivHTeqnmhL6vLG6m24l8HxOGBtV-aq5AgllUaKn0H3e7JpA0HoumDSbGpT42z-mxe6pH2bHre7qA8lHPG-6xP0IZL_SYi-Hfsyx9zIbB11wpX_Vy-WV1fGfKHzLYwWtOPYqukeV3_fsSEuVy-WVZ1gMuqza3t5l1f..&priceTId=2100c84717388323975413307e0c1d&skuId=4911951894553&spm=a21n57.imgsearch.item.56.2518523cimYdXm&utparam=%7B%22aplus_abtest%22%3A%22ef7dffae247a2001e6d3469129aa6951%22%7D&xxc=taobaoSearch
nonce : url_id='656459068807' ep='cover_0.0.49'

'''


params='{"id":"843141379031","detail_v":"3.3.2","exParams":"{\\"abbucket\\":\\"18\\",\\"id\\":\\"843141379031\\",\\"ns\\":\\"1\\",\\"priceTId\\":\\"2100c84717388323975413307e0c1d\\",\\"skuId\\":\\"5617801440266\\",\\"spm\\":\\"a21n57.imgsearch.item.57.2518523cimYdXm\\",\\"utparam\\":\\"{\\\\\\"aplus_abtest\\\\\\":\\\\\\"78a1de09230c5f1239588aa211a72ee1\\\\\\"}\\",\\"xxc\\":\\"taobaoSearch\\",\\"queryParams\\":\\"abbucket=18&id=843141379031&ns=1&priceTId=2100c84717388323975413307e0c1d&skuId=5617801440266&spm=a21n57.imgsearch.item.57.2518523cimYdXm&utparam=%7B%22aplus_abtest%22%3A%2278a1de09230c5f1239588aa211a72ee1%22%7D&xxc=taobaoSearch\\",\\"domain\\":\\"https://detail.tmall.hk\\",\\"path_name\\":\\"/hk/item.htm\\",\\"pcSource\\":\\"pcTaobaoMain\\",\\"nonce\\":\\"e1dd4e508c0ad370b0035a50d5d607c691267c7537252b4e1cb84217d125fc34\\",\\"logicVer\\":\\"cover_0.0.49\\"}"}'

'''
多次验证
针对令牌过期
'''
import hashlib

origin_sign = "5d4ff203d3405f20b93bf0de7f618625"
token = os.environ["TB_TOKEN"]
t = 1738834871270
appkey = "12574478"

string = f"{token}&{t}&{appkey}&"+'{"id":"843141379031","detail_v":"3.3.2","exParams":"{\\"abbucket\\":\\"18\\",\\"id\\":\\"843141379031\\",\\"ns\\":\\"1\\",\\"priceTId\\":\\"2100c84717388323975413307e0c1d\\",\\"skuId\\":\\"5617801440266\\",\\"spm\\":\\"a21n57.imgsearch.item.57.2518523cimYdXm\\",\\"utparam\\":\\"{\\\\\\"aplus_abtest\\\\\\":\\\\\\"78a1de09230c5f1239588aa211a72ee1\\\\\\"}\\",\\"xxc\\":\\"taobaoSearch\\",\\"queryParams\\":\\"abbucket=18&id=843141379031&ns=1&priceTId=2100c84717388323975413307e0c1d&skuId=5617801440266&spm=a21n57.imgsearch.item.57.2518523cimYdXm&utparam=%7B%22aplus_abtest%22%3A%2278a1de09230c5f1239588aa211a72ee1%22%7D&xxc=taobaoSearch\\",\\"domain\\":\\"https://detail.tmall.hk\\",\\"path_name\\":\\"/hk/item.htm\\",\\"pcSource\\":\\"pcTaobaoMain\\",\\"nonce\\":\\"e1dd4e508c0ad370b0035a50d5d607c691267c7537252b4e1cb84217d125fc34\\",\\"logicVer\\":\\"cover_0.0.49\\"}"}'
string =  f"{token}&{t}&{appkey}&"+params
#

def validate_sign(token,t,params):
    string = f"{token}&{t}&{appkey}&" + params
    MD5 = hashlib.md5()
    MD5.update(string.encode('utf-8'))
    sign = MD5.hexdigest()
    hashlib.sha256()
    print(sign)

validate_sign(token,t,params)

params='{"id":"843141379031","detail_v":"3.3.2","exParams":"{\\"abbucket\\":\\"18\\",\\"id\\":\\"843141379031\\",\\"ns\\":\\"1\\",\\"priceTId\\":\\"2100cffb17389222596695018e0a1f\\",\\"skuId\\":\\"5617801440266\\",\\"utparam\\":\\"{\\\\\\"aplus_abtest\\\\\\":\\\\\\"3cab96d3db725c214214f4ed141f4487\\\\\\"}\\",\\"xxc\\":\\"taobaoSearch\\",\\"queryParams\\":\\"abbucket=18&id=843141379031&ns=1&priceTId=2100cffb17389222596695018e0a1f&skuId=5617801440266&utparam=%7B%22aplus_abtest%22%3A%223cab96d3db725c214214f4ed141f4487%22%7D&xxc=taobaoSearch\\",\\"domain\\":\\"https://detail.tmall.hk\\",\\"path_name\\":\\"/hk/item.htm\\",\\"pcSource\\":\\"pcTaobaoMain\\",\\"nonce\\":\\"e1dd4e508c0ad370b0035a50d5d607c691267c7537252b4e1cb84217d125fc34\\",\\"logicVer\\":\\"cover_0.0.49\\"}"}'
validate_sign(token=os.environ["TB_TOKEN"],t="1738922253794",params=params)