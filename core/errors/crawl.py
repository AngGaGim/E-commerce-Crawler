from libs.exception import BaseHTTPException


class TBLoginError(BaseHTTPException):
    error_code = 'tb_login_error'
    description = '淘宝登录失败'
    code = 400


class TBValidatePorcessError(BaseHTTPException):
    error_code = 'tb_valid_process_error'
    description = '淘宝首页验证处理失败'
    code = 400

class JDNoMatchingGoodsBeSearchedError(BaseHTTPException):
    error_code = 'jd_no_matching_goods_be_searched_error'
    description = '京东没有匹配的商品被搜索'
    code = 400

class JDProductRemoval(BaseHTTPException):
    error_code = 'jd_no_matching_goods_be_searched_error'
    description = '京东商品可能已经下架'
    code = 400