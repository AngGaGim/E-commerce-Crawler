import base64
import logging
import os

import requests


def image_to_base64_without_prefix(image_path):
    with open(image_path, "rb") as image_file:
        # 读取图片内容
        image_data = image_file.read()
        # 转换为Base64格式
        base64_encoded = base64.b64encode(image_data).decode("utf-8")
        return base64_encoded

# 测试代码
image_path = "../../img/downloaded_image.jpg"  # 替换为你的图片路径
base64_string = image_to_base64_without_prefix(image_path)
print(base64_string)

def get_goods_pic(title: str, pic_url: str, folder_path: str) -> dict:
    """
    获取请求的图片
    :param title: 图片名称
    :param pic_url: 图片的连接
    :param folder_path: 保存图片的根路径
    :return: 返回状态
    """
    if title == '' or pic_url == '':
        logging.error(f'获取{title}图片名称为空或图片链接为空')
        return {'error': f'获取{title}图片名称为空或图片链接为空'}
    try:
        response = requests.get(pic_url)
        if response.status_code == 200:
            if not os.path.exists(folder_path):
                os.makedirs(folder_path)
            with open(f"{folder_path}/downloaded_image.jpg", "wb") as f:
                f.write(response.content)
            logging.info(f"获取{title}图片获取成功")
        else:
            logging.error(f"获取{title}图片发生错误，请求失败，状态码：{response.status_code}")
    except Exception as e:
        logging.error(e)
        return {'error': f"获取{title}图片发生错误：{e}"}
    return {'success': f'获取{title}图片：获取成功'}