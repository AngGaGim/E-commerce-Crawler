import logging
from io import BytesIO

from openpyxl.reader.excel import load_workbook
from werkzeug.datastructures import FileStorage
from models.goods import PricingDatasetJD
from extensions.ext_database import db


def get_excel_data(excel_data: FileStorage) -> list:
    """
    解析 Excel 文件
    :param excel_data: Excel 文件对象
    :return: 返回数据 ['包名', '图片 url']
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
            excel_format_dict.update({'title': row[0]})
            excel_format_dict.update({'brand': row[2]})
            excel_format_dict.update({'id': row[9]})
            excel_format_dict.update({'supply_price': row[13]})
            excel_format_dict.update({'url': row[19]})
            excel_format_list.append(excel_format_dict.copy())

        if insert_to_db(excel_format_list):logging.info(f"写入数据库成功")
        else: logging.error(f"写入数据库失败")
        return excel_format_list

def insert_to_db(excel_data: list):
    """
    将数据导入到数据库
    :param excel_data: 一行 Excel 的数据
    :return:
    """
    for data in excel_data:
        try:
            goods = PricingDatasetJD(
                goods_id=data['title'],
                j_goods_name=data['brand'],
                j_goods_shop_url=data['id'],
                j_goods_price=data['supply_price'],
                j_goods_number=data['url'])
            db.session.add(goods)
            db.session.commit()
            logging.info(f"写入数据：{goods}")
        except Exception as e:
            logging.error(e)
            return False
    return True

