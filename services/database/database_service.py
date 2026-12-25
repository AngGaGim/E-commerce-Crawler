import json
import logging
import time

from models.goods.base_goods import (
    BaseDatesets,
    BaseTask,
    CawlPlatform,
    CrawlStatus
)
from models.goods.goods import JDDatasets, TBDatasets, Goods, CrawlTask,DetailDatasets

from extensions.ext_database import db
from typing import Union, Optional
from flask import current_app as app


class DatabaseService:

    @staticmethod
    def update_detail_crawl_task_status(list_goods_id,platform,crawl_status,error=None):
        """ 更新详情页采集任务 """

        with app.app_context():
            try:
                model_name = f"{platform.upper()}Datasets"
                datasets = globals().get(model_name)

                list_goods = db.session.query(datasets).filter(datasets.id == list_goods_id).first()
                if not list_goods:
                    print(f"列表商品 {list_goods_id} 不存在!")
                    return None

                setattr(list_goods, 'detail_task_status', crawl_status)
                if crawl_status == CrawlStatus.FAILED.value:
                    list_goods.error = error

                db.session.add(list_goods)
                db.session.commit()

                print("更新任务状态成功!")


            except Exception as e:
                print(f"初始化爬虫任务失败: {e}")
                db.session.rollback()  # 发生异常时回滚事务
                raise


    @staticmethod
    def init_crawl_task(goods_id, goods_name, platform):
        """ 初始化爬虫任务 """

        try:
            with app.app_context():
                # 创建新的爬虫任务
                # task = CrawlTask(
                #     goods_id=goods_id,
                #     name=goods_name,
                #     platform=platform,
                #     status=CrawlStatus.CRAWLING.value
                # )
                # db.session.add(task)
                # db.session.flush()
                # 使用 filter() 查询指定 goods_id 的商品
                goods = db.session.query(Goods).filter(Goods.id == goods_id).first()

                # 如果没有找到对应的商品，则抛出异常
                if not goods:
                    print(f"商品 {goods_id} 不存在!")
                    return None

                # 动态设置爬虫状态
                platform_status_field = f'{platform}_task_status'
                platform_task_id = f'{platform}_task_id'

                setattr(goods, platform_status_field, CrawlStatus.CRAWLING.value)
                # setattr(goods, platform_task_id, task.id)

                # 将任务和商品对象添加到数据库 session
                db.session.add(goods)
                # db.session.add(task)
                db.session.commit()

                print("创建任务成功!")
                # return task  # 返回创建的任务对象

        except Exception as e:
            print(f"初始化爬虫任务失败: {e}")
            raise

    @staticmethod
    def get_waiting_goods(limit: Optional[int] = 10) -> Goods:
        """ Get all pending goods """

        if limit == 0 or limit is None:
            goods_items = db.session.query(Goods).filter(
                Goods.is_completed == False,
            ).all()
        else:
            goods_items = db.session.query(Goods).filter(
                Goods.is_completed == False,
            ).limit(limit).all()

        return goods_items


    @staticmethod
    def update_goods_task_crawl_status(goods_id, platform, crawl_status,retries=1,cost_time=0,error=None):
        """Update the crawl status of a single good task"""

        with app.app_context():
            try:

                goods = db.session.query(Goods).filter(
                    Goods.id == goods_id).first()

                if goods:

                    # 更新 goods 对应平台的任务状态
                    setattr(goods, f"{platform}_task_status", crawl_status)

                    if crawl_status == CrawlStatus.FAILED.value:
                        goods.error = error

                    db.session.add(goods)
                    # 提交事务
                    db.session.commit()
                    print("更新任务状态成功！")

                else:
                    print(f"Goods with id {goods_id} not found")

            except Exception as e:
                db.session.rollback()  # 发生异常时回滚事务
                print(f"Error updating crawl status: {e}")

        # with app.app_context():
        #     try:
        #         goods_task_id = getattr(Goods, f'{platform}_task_id')
        #
        #         # 查询 goods 和 CrawlTask 一次，避免多次查询
        #         goods = db.session.query(Goods, CrawlTask).join(CrawlTask,
        #                                                         goods_task_id == CrawlTask.id).filter(
        #             Goods.id == goods_id).first()
        #
        #         if goods:
        #             goods, task = goods  # 解包结果
        #
        #             # 更新 goods 对应平台的任务状态
        #             setattr(goods, f"{platform}_task_status", crawl_status)
        #
        #             # 更新 CrawlTask 状态
        #             task.status = crawl_status
        #             task.cost_time = cost_time
        #             task.retries = retries
        #             if crawl_status == CrawlStatus.FAILED.value:
        #                 task.error = error
        #             db.session.add_all([goods, task])
        #             # 提交事务
        #             db.session.commit()
        #             print("更新任务状态成功！")
        #
        #         else:
        #             print(f"Goods with id {goods_id} not found")
        #
        #     except Exception as e:
        #         db.session.rollback()  # 发生异常时回滚事务
        #         print(f"Error updating crawl status: {e}")


    @staticmethod
    def write_datasets(platform: CawlPlatform, data_list: list):
        """ write all datasets to the database """

        try:
            start_time = time.time()
            if platform == CawlPlatform.JD or platform == CawlPlatform.JD.value:
                with app.app_context():
                    datasets_objects = [JDDatasets(**data) for data in data_list]
                    db.session.bulk_save_objects(datasets_objects)
                    db.session.commit()

                # datasets_objects = [JDDatasets(**data) for data in data_list]
            elif platform == CawlPlatform.TB or platform == CawlPlatform.TB.value:
                with app.app_context():
                    datasets_objects = [TBDatasets(**data) for data in data_list]
                    db.session.bulk_save_objects(datasets_objects)
                    db.session.commit()

            else:
                raise ValueError(f"Unsupported platform: {platform}")

            print(f"添加 {len(data_list)} 条记录到表{platform}_datasets,耗时:{time.time() - start_time}")

        except Exception as e:
            print(f"DatabaseService.write_datasets error: {e}")


    @staticmethod
    def write_detail_datasets(platform, data_list: list):

        try:
            start_time = time.time()
            with app.app_context():
                for data in data_list:
                    # 查找是否已经存在相同 sku_id 的记录
                    existing_record = db.session.query(DetailDatasets).filter_by(platform=platform,sku_id=data['sku_id']).first()

                    if existing_record:
                        # 如果存在相同的 sku_id，进行更新操作
                        for key, value in data.items():
                            setattr(existing_record, key, value)
                    else:
                        # 如果不存在相同的 sku_id，插入新的记录
                        new_record = DetailDatasets(**data)
                        db.session.add(new_record)

                # 提交所有更改
                db.session.commit()
            print(f"添加 {len(data_list)} 条记录到表 detail_datasets,耗时:{time.time() - start_time}")

        except Exception as e:
            print(f"DatabaseService.write_datasets error: {e}")

    @staticmethod
    def update_jd_detail_search_is_finished(goods_list_item, detail_img_urls):
        """京东详情页爬取成功后更改列表页爬取状态并向列表页插入详情图"""
        with app.app_context():
            logging.info(f"京东爬虫：更改{goods_list_item['id']}在 JDDatasets 的状态")
            db.session.query(JDDatasets).filter(JDDatasets.id == goods_list_item['id']).update({
                JDDatasets.detail_task_status: CrawlStatus.FINISHED.value,
                JDDatasets.detail_img_urls: json.dumps(detail_img_urls)
            })
            db.session.commit()
            logging.info(f"京东爬虫：更改成功")
