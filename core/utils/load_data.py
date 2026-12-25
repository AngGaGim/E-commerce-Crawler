import logging
import os
from io import BytesIO

import requests
import pandas as pd
from openpyxl.reader.excel import load_workbook
from werkzeug.datastructures import FileStorage


def creat_file(folder_path: str):

    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        logging.info(f"文件夹 '{folder_path}' 创建成功！")
        return True
    else:
        return False

def delete_file(folder_path: str):
    if os.path.exists(folder_path) and os.path.isdir(folder_path):
        # 遍历文件夹中的文件
        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)

            # 判断是否为文件，如果是文件则删除
            if os.path.isfile(file_path):
                os.remove(file_path)
        return True
    else:
        return False

def get_goods_pic(sku_id: str, title: str, pic_url: str, save_file_path: str) -> bool:
    """
    获取请求的图片
    :param sku_id: 商品编号
    :param title: 图片名称
    :param pic_url: 图片的连接
    :param save_file_path: 保存图片的路径
    :return: 返回状态
    """
    if title == '' or pic_url == '':
        logging.error(f'获取{title}图片名称为空或图片链接为空')
        return False
    try:
        response = requests.get(pic_url)
        if response.status_code == 200:
            creat_file(save_file_path)
            with open(f"{save_file_path}/{sku_id}.jpg", "wb") as f:
                f.write(response.content)
            logging.info(f"获取{title}图片获取成功")
        else:
            logging.error(f"获取{title}图片发生错误，请求失败，状态码：{response.status_code}")
            return False
    except Exception as e:
        logging.error(e)
        return False
    return True

def get_excel_data(excel_data: FileStorage) -> list:
    """
    解析 Excel 文件
    :param excel_data: Excel 文件对象
    :return: 返回数据 [{},{},{}...]
    """
    if excel_data:
        data = list()
        excel_format_list = list()
        excel_format_dict = dict()
        try:
            file_stream = BytesIO(excel_data.read())
            workbook = load_workbook(file_stream)
            sheet = workbook.active
            for row in sheet.iter_rows(min_row=1, max_row=sheet.max_row, min_col=1, max_col=sheet.max_column,
                                       values_only=True):
                data.append(row)
        except Exception as e:
            logging.error(f"处理文件时出错: {e}")

        for row in data[3:]:
            excel_format_dict.update({'name': row[0]})
            excel_format_dict.update({'brand': row[2]})
            excel_format_dict.update({'sku_id': row[9]})
            excel_format_dict.update({'supply_price': row[13]})
            excel_format_dict.update({'main_img_url': row[19]})
            excel_format_list.append(excel_format_dict.copy())

        return excel_format_list

def get_taobao_excel_data(excel_data: FileStorage, goods_id) -> list:
    """
    解析 Excel 文件
    :param excel_data: Excel 文件对象
    :return: 返回数据 [{},{},{}...]
    """
    if excel_data:
        data = list()
        excel_format_list = list()
        excel_format_dict = dict()
        try:
            file_stream = BytesIO(excel_data.read())
            workbook = load_workbook(file_stream)
            sheet = workbook.active
            for row in sheet.iter_rows(min_row=1, max_row=sheet.max_row, min_col=1, max_col=sheet.max_column,
                                       values_only=True):
                data.append(row)
        except Exception as e:
            logging.error(f"处理文件时出错: {e}")

        for row in data[1:]:
            if str(row[0]) == str(goods_id) and row[10] is not False and row[7] is not False:
                excel_format_dict.update({'goods_id': row[0]})
                excel_format_dict.update({'sku_url': row[2]})
                excel_format_dict.update({'shop_type': row[7]})
                excel_format_dict.update({'lowest_price': row[8]})
                excel_format_dict.update({'is_same_brand': row[10]})
                excel_format_list.append(excel_format_dict.copy())

        return excel_format_list

def get_jd_excel_data(excel_data: FileStorage, goods_id) -> list:
    """
    解析 Excel 文件
    :param excel_data: Excel 文件对象
    :return: 返回数据 [{},{},{}...]
    """
    if excel_data:
        data = list()
        excel_format_list = list()
        excel_format_dict = dict()
        try:
            file_stream = BytesIO(excel_data.read())
            workbook = load_workbook(file_stream)
            sheet = workbook.active
            for row in sheet.iter_rows(min_row=1, max_row=sheet.max_row, min_col=1, max_col=sheet.max_column,
                                       values_only=True):
                data.append(row)
        except Exception as e:
            logging.error(f"处理文件时出错: {e}")

        for row in data[1:]:
            if str(row[0]) == str(goods_id) and row[11] is not False and row[8] is not False:
                excel_format_dict.update({'goods_id': row[0]})
                excel_format_dict.update({'sku_url': row[3]})
                excel_format_dict.update({'shop_type': row[8]})
                excel_format_dict.update({'lowest_price': row[9]})
                excel_format_dict.update({'is_same_brand': row[11]})
                excel_format_list.append(excel_format_dict.copy())

        return excel_format_list

def write_as_excel(result_data, file_path):
    # 将数据转换为 DataFrame
    df = pd.DataFrame(result_data)
    # 文件路径
    # 如果文件存在，追加数据，否则创建新文件
    try:
        # 尝试加载文件
        existing_df = pd.read_excel(file_path, engine='openpyxl')
        # 将新数据添加到现有数据
        df = pd.concat([existing_df, df], ignore_index=True)
    except FileNotFoundError:
        # 文件不存在时，直接创建新的 DataFrame
        pass
    # 将数据写入 Excel 文件
    df.to_excel(file_path, index=False, engine='openpyxl')
    print(f"数据已保存到 {file_path}")

def get_taobao_goods_excel_data(target_goods: FileStorage):
    if target_goods:
        data = list()
        target_goods_format_list = list()
        target_goods_format_dict = dict()
        try:
            file_stream = BytesIO(target_goods.read())
            workbook = load_workbook(file_stream)
            sheet = workbook.active
            for row in sheet.iter_rows(min_row=1, max_row=sheet.max_row, min_col=1, max_col=sheet.max_column,
                                       values_only=True):
                data.append(row)
        except Exception as e:
            logging.error(f"处理文件时出错: {e}")

        for row in data[3:30]:
            target_goods_format_dict.update({'goods_id': row[9]})
            target_goods_format_dict.update({'main_pic_url': row[19]})
            target_goods_format_list.append(target_goods_format_dict.copy())


        return target_goods_format_list

def write_url_as_excel(result_data, path):
    df = pd.DataFrame([result_data])
    df.to_csv(path, index=False, header=not pd.io.common.file_exists(path), mode='a')
    print(f"数据已保存到 {path}")


if __name__ == '__main__':
    get_goods_pic('104070101-ABG1', 'GUCCI 古驰  女士大号杀手包',
                  "https://img11.360buyimg.com/n1/s350x467_jfs/t1/256266/18/18160/98097/67a55fceFd9c14b90/aacd15f0ba8c514c.jpg",
                  'img')