def str_to_dict(cookie_str):
    """ 将字符串cookie转换成字典 """
    cookie_dict = {}
    for cookie in cookie_str.split('; '):
        key, value = cookie.split('=')
        cookie_dict[key] = value
    return cookie_dict


def get_value_from_dict(cookie_dict, key):
    return cookie_dict.get(key, None)
