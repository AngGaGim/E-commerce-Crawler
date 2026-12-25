from io import BytesIO

import openpyxl
from openpyxl.reader.excel import load_workbook
import threading
import string

from werkzeug.datastructures import FileStorage

from extensions.ext_storage import storage
from extensions.ext_database import db

from models.goods.goods import Goods
from models.goods.base_goods import CrawlStatus
from models.goods.goods import DatasetsToDBColumns, PricingSheetToDBColumns, GoodsSheetToDBColumns
from models.goods.goods import TBDatasets, JDDatasets

from core.errors.file import FileOperationError, FileAnalysisError
from core.errors.database import DatabaseOperationError, DataNotFoundError

from concurrent.futures import ThreadPoolExecutor

from flask import current_app as app

import logging

logger = logging.getLogger(__name__)


class ExcelService:

    @staticmethod
    def input(excel_data: FileStorage, platforms: list = ['tb', 'jd'], input_max_numbers: str = 50) -> bool:

        tasks_dict = {}
        # tasks_dict['platforms'] = platforms
        for platform in platforms:
            tasks_dict[f"{platform}_task_status"] = CrawlStatus.WAITING.value

        if excel_data:
            alphabet = string.ascii_uppercase
            fields = vars(GoodsSheetToDBColumns)['_member_names_']
            filtered_data = []
            try:
                file_stream = BytesIO(excel_data.read())
                workbook = load_workbook(file_stream)
                sheet = workbook.active
                max_row = sheet.max_row if input_max_numbers is None else input_max_numbers
                for row in sheet.iter_rows(min_row=4, max_row=max_row, min_col=1, max_col=sheet.max_column,
                                           values_only=True):
                    temp_dict = {
                        field: row[alphabet.index(getattr(GoodsSheetToDBColumns, field).index)]
                        for field in fields
                    }
                    temp_dict.update(tasks_dict)
                    filtered_data.append(temp_dict)
                ExcelService._insert_to_db(filtered_data)
                return True

            except Exception as e:
                logger.error(f"导入数据库失败: {e.args}")
                raise FileAnalysisError(f"导入数据库失败: {e}")

    @staticmethod
    def _insert_to_db(excel_data: list) -> bool:

        try:

            goods_objects = [
                Goods(**data) for data in excel_data
            ]

            # 获取所有已存在的sku_id和name
            existing_skus = set(
                db.session.query(Goods.sku_id, Goods.name).all()
            )

            new_goods_objects = []

            for goods in goods_objects:
                # 检查是否存在相同的 sku_id 和 name
                if (goods.sku_id, goods.name) not in existing_skus:
                    new_goods_objects.append(goods)
                    existing_skus.add((goods.sku_id, goods.name))  # 防止重复

            if new_goods_objects:
                db.session.bulk_save_objects(new_goods_objects)
                db.session.commit()
                # goods_items = db.session.query(Goods).all()
                # for goods in goods_items:
                #     tb_task = TBTask(
                #         goods_id = goods.id,
                #         name = goods.name
                #     )
                #     jd_task = JDTask(
                #         goods_id = goods.id,
                #         name = goods.name
                #     )
                #
                #     db.session.add(jd_task)
                #     db.session.add(tb_task)
                #     db.session.commit()

                logger.info(f"批量写入 {len(new_goods_objects)} 条数据成功")
            else:
                logger.info("没有新的数据需要插入")

        except Exception as e:
            logger.error(f"数据库写入失败:{e}")
            db.session.rollback()
            raise DatabaseOperationError(f"数据库写入失败:{e}")

    @staticmethod
    def output_test():
        """ 导出测试代码 """
        template_path = r"E:\price-comparator\example\template.xlsx"
        wb = openpyxl.load_workbook(template_path)
        pricing_datasets = [
            {
                'sku_id': '123477',
                'name': '商品1',
                'brand': '品牌A',
                'main_img_url': 'http://example.com/img1.jpg',
                'supply_price': 100.00,
                'jd_title': '京东商品标题1',
                'jd_main_img_url': 'http://example.com/jd_img1.jpg',
                'jd_net_price': 150.00,
                'jd_retail_price': 180.00,
                'jd_sales': 500,
                'jd_shop': '京东店铺1',
                'jd_sku_url': 'http://example.com/jd_sku1',
                'tb_title': '淘宝商品标题1',
                'tb_main_img_url': 'http://example.com/tb_img1.jpg',
                'tb_net_price': 140.00,
                'tb_retail_price': 170.00,
                'tb_sales': 300,
                'tb_shop': '淘宝店铺1',
                'tb_shop_type': '旗舰店',
                'tb_sku_url': 'http://example.com/tb_sku1',
            },
            {
                'sku_id': '123477',
                'name': '商品1',
                'brand': '品牌A',
                'main_img_url': 'http://example.com/img1.jpg',
                'supply_price': 100.00,
                'jd_title': '京东商品标题1',
                'jd_main_img_url': 'http://example.com/jd_img1.jpg',
                'jd_net_price': 150.00,
                'jd_retail_price': 180.00,
                'jd_sales': 500,
                'jd_shop': '京东店铺1',
                'jd_sku_url': 'http://example.com/jd_sku1',
                'tb_title': '淘宝商品标题1',
                'tb_main_img_url': 'http://example.com/tb_img1.jpg',
                'tb_net_price': 140.00,
                'tb_retail_price': 170.00,
                'tb_sales': 300,
                'tb_shop': '淘宝店铺1',
                'tb_shop_type': '旗舰店',
                'tb_sku_url': 'http://example.com/tb_sku1',
            }
        ]
        valid_goods_id_list = [1]
        try:
            with ThreadPoolExecutor(max_workers=3) as executor:
                future1 = executor.submit(ExcelService.output_pricing_datasets_thread, wb['定价表'], pricing_datasets)
                # future2 = executor.submit(ExcelService.output_datasets_thread, (wb['京东查询表'], valid_goods_id_list, JDDatasets))
                # future3 = executor.submit(ExcelService.output_datasets_thread, (wb['淘宝查询表'], valid_goods_id_list, TBDatasets))
                result1 = future1.result()
                # result2 = future2.result()
                # result3 = future3.result()

                if result1:
                    output_path = r"E:\price-comparator\example\output.xlsx"
                    wb.save(output_path)
                    print("导出成功!")
                    return output_path

        except Exception as e:
            logger.error(f"导出数据失败: {e}")
            raise FileOperationError(f'导出数据失败: {e}')

    @staticmethod
    def output() -> bool:
        '''
        导出数据库数据到excel文件中
        '''

        try:

            template_path = storage.get_full_path('example/template.xlsx')
            wb = openpyxl.load_workbook(template_path)

            # 获取有效的定价数据
            valid_goods_id_list, pricing_datasets = ExcelService._get_pricing_datasets()
            if len(pricing_datasets) == 0:
                raise DataNotFoundError("暂无有效的数据可导出")

            with ThreadPoolExecutor(max_workers=3) as executor:
                future1 = executor.submit(ExcelService.output_pricing_datasets_thread, wb['定价表'], pricing_datasets)
                # future2 = executor.submit(ExcelService.output_datasets_thread, (wb['京东查询表'], valid_goods_id_list, JDDatasets))
                future3 = executor.submit(ExcelService.output_datasets_thread, wb['淘宝查询表'], valid_goods_id_list,
                                          TBDatasets)
                result1 = future1.result()
                # result2 = future2.result()
                result3 = future3.result()

                if result1 and result3:
                    output_path = storage.get_full_path('example/output.xlsx')
                    wb.save(output_path)
                    print("导出成功!")
                    return output_path

        except DataNotFoundError:
            raise

        except Exception as e:
            logger.error(f"导出数据失败: {e}")
            raise FileOperationError(f'导出数据失败: {e}')

    @staticmethod
    def output_datasets_thread(ws, goods_id_list, dataset_class) -> bool:
        """ 写入查询表线程，通用方法 """
        try:
            # 根据有效的goods_id筛选出有效的爬虫任务id
            from app import app
            with app.app_context():
                # 批量查询Goods表中的sku_id并映射到goods_id
                goods_mapping = {goods.id: goods.sku_id for goods in
                                 db.session.query(Goods.id, Goods.sku_id).filter(Goods.id.in_(goods_id_list)).all()}
                # 获取数据集
                datasets = db.session.query(dataset_class).filter(dataset_class.goods_id.in_(goods_id_list)).all()

                row_idx = 2
                for dataset in datasets:
                    for column in DatasetsToDBColumns:
                        # 判断如果是主商品条码，获取sku_id，否则直接获取dataset中的字段值
                        if column.label == '主商品条码':
                            value = goods_mapping.get(dataset.goods_id, None)  # 使用预先批量获取的sku_id映射
                        else:
                            value = getattr(dataset, column.name, None)

                        # 填充Excel单元格
                        ws[column.index + str(row_idx)] = value

                    row_idx += 1
                # 写入数据
                # for row_idx, data in enumerate(datasets, start=2):
                #     for column in DatasetsToDBColumns:
                #         # 获取列索引并写入相应的数据
                #         ws[column.index + str(row_idx)] = data[column.name]
                return True
        except Exception as e:
            print(e)
            return False

    @staticmethod
    def output_pricing_datasets_thread(ws, pricing_datasets) -> bool:
        """ 写入定价表线程 """
        try:
            print(f"pricing_datasets: {pricing_datasets[0]}")
            # 写入数据
            for row_idx, data in enumerate(pricing_datasets, start=3):
                for column in PricingSheetToDBColumns:
                    # 获取列索引并写入相应的数据
                    ws[column.index + str(row_idx)] = data[column.name]
            return True
        except Exception as e:
            print(f"写入定价表失败:", e)
            return False

    @staticmethod
    def _get_pricing_datasets():
        with app.app_context():
            goods_items = db.session.query(Goods).filter(
                Goods.is_completed == True
            ).all()
            valid_goods_id_list = [goods.id for goods in goods_items]
            pricing_datasets = [goods.to_excel_dict() for goods in goods_items]

            return valid_goods_id_list, pricing_datasets

# if __name__ == '__main__':
#     ExcelService.output_test()
