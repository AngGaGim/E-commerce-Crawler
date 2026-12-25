"""
重构多平台爬虫架构

方案一：
使用scrapy框架
接口: 输入excel文件 --> 异步--> 创建一个scrapy线程，每次执行10/n条 -->
轮循任务： 读取goods表获取未处理的数据 --> 创建scrapy线程执行爬虫

方案二:
创建两个线程，分别调用
"""
import json
import logging
import re
from sqlalchemy import or_

from models.goods.base_goods import CawlPlatform, CrawlStatus
from models.goods.goods import TBDatasets, Goods, JDDatasets, DetailDatasets
from models.goods.base_goods import ShopType

from services.database.database_service import DatabaseService
from services.goods.jd_crawl_detail_service import JDCrawlDetailService
from services.goods.jd_crawl_service import JDCrawlService
from services.goods.tb_crawl_service import TBCrawlService
from services.goods.tb_crawl_detail_service import TBCrawlDetailService

from core.errors.crawl import TBLoginError, TBValidatePorcessError, TBGoodsNotFoundError,JDNoMatchingGoodsBeSearchedError, JDProductRemoval


from concurrent.futures import ThreadPoolExecutor
from sqlalchemy.orm import sessionmaker

from extensions.ext_database import db
import time
import random

from tasks.goods.filter_task import filter_datasets_task


class CrawlService():
    def __init__(self):
        pass

    def crawl(self):

        # 同步爬虫
        with ThreadPoolExecutor(max_workers=2) as executor:
            future2 = executor.submit(self.tb_crawl)
            result2 = future2.result()

    def jd_crawl(self):
        """
        列表页爬虫

        """
        from app import app
        # jd_craw_service = JDCrawlService()
        # error_nums = 0
        with app.app_context():
            Session = sessionmaker(bind=db.engine)
            session = Session()
            jd_goods_item_list = db.session.query(Goods).filter(
                Goods.jd_task_status != CrawlStatus.FINISHED.value,
                Goods.tb_task_status == CrawlStatus.FINISHED.value,
            ).order_by(Goods.created_at).all()
            session.close()
            logging.info(f"京东爬虫：共有{len(jd_goods_item_list)}个商品的详情页需要搜索")

            for idx, goods_item in enumerate(jd_goods_item_list, start=1):
                jd_craw_service = JDCrawlService()
                start_time = time.time()
                try:
                    logging.info(f"京东爬虫：开始搜索第{idx}个商品")

                    if idx % 6 == 0:
                        logging.info(f"京东爬虫：暂时停止爬虫")
                        time.sleep(789)
                    goods_id = goods_item.id

                    jd_craw_service.run(goods_item)

                    # 初始化商品列表采集任务状态
                    DatabaseService.init_crawl_task(goods_id, goods_item.name, CawlPlatform.JD.value)
                    cost_time = time.time() - start_time
                    # 更新商品列表采集任务状态
                    DatabaseService.update_goods_task_crawl_status(goods_id=goods_id,
                                                                   platform=CawlPlatform.JD.value,
                                                                   crawl_status=CrawlStatus.FINISHED.value,
                                                                   cost_time=cost_time)
                except JDNoMatchingGoodsBeSearchedError as e:
                    cost_time = time.time() - start_time
                    DatabaseService.update_goods_task_crawl_status(goods_id=goods_id,
                                                                   platform=CawlPlatform.JD.value,
                                                                   crawl_status=CrawlStatus.FAILED.value,
                                                                   error=str(e),
                                                                   cost_time=cost_time)

    def tb_crawl(self):
        """
        列表页爬虫

        """
        from app import app
        tb_craw_service = TBCrawlService()
        error_nums = 0
        with app.app_context():
            Session = sessionmaker(bind=db.engine)
            session = Session()

            tb_goods_item_list = db.session.query(Goods).filter(
                Goods.tb_task_status != CrawlStatus.FINISHED.value).order_by(Goods.created_at).all()
            session.close()
            for idx, goods_item in enumerate(tb_goods_item_list, start=1):
                start_time = time.time()
                try:
                    goods_id = goods_item.id

                    # 初始化商品列表采集任务状态
                    DatabaseService.init_crawl_task(goods_id, goods_item.name, CawlPlatform.TB.value)
                    tb_craw_service.run(goods_item)

                    cost_time = time.time() - start_time

                    # 更新商品列表采集任务状态
                    DatabaseService.update_goods_task_crawl_status(goods_id=goods_id, platform=CawlPlatform.TB.value,
                                                                   crawl_status=CrawlStatus.FINISHED.value,
                                                                   cost_time=cost_time)

                    print(f"当前爬取第{idx}个，任务: {goods_item.id} 淘宝采集成功 耗时:{cost_time}")

                    # 异步处理
                    # filter_datasets_task.delay()


                except TBLoginError as e:
                    error_nums += 1
                    # todo:登录失败尝试更换cookie，重新访问
                    cost_time = time.time() - start_time
                    DatabaseService.update_goods_task_crawl_status(goods_id=goods_id, platform=CawlPlatform.TB.value,
                                                                   crawl_status=CrawlStatus.FAILED.value, error=str(e),
                                                                   cost_time=cost_time)

                    print(f"当前爬取第{idx}个，任务: {goods_item.id} 淘宝平台采集失败 错误:{str(e)}")
                    break
                except TBValidatePorcessError as e:
                    # todo:首页弹窗处理失败，可能存活动领券弹窗等除验证码滑块的弹窗
                    cost_time = time.time() - start_time
                    DatabaseService.update_goods_task_crawl_status(goods_id=goods_id, platform=CawlPlatform.TB.value,
                                                                   crawl_status=CrawlStatus.FAILED.value, error=str(e),
                                                                   cost_time=cost_time)

                    print(f"当前爬取第{idx}个，任务: {goods_item.id} 淘宝平台采集失败 错误:{str(e)}")
                    break

                except Exception as e:
                    error_nums += 1
                    cost_time = time.time() - start_time
                    DatabaseService.update_goods_task_crawl_status(goods_id=goods_id, platform=CawlPlatform.TB.value,
                                                                   crawl_status=CrawlStatus.FAILED.value, error=str(e),
                                                                   cost_time=cost_time)

                    print(f"当前爬取第{idx}个，任务: {goods_item.id} 淘宝平台采集失败 错误:{str(e)}")

                    continue

    def tb_detail_crawl(self):
        """
        淘宝详情页
        """

        service = TBCrawlDetailByBrowserApiService()
        from app import app
        with app.app_context():

            goods_id_items = db.session.query(Goods).order_by(Goods.created_at,
                                                              Goods.tb_task_status == CrawlStatus.FINISHED.value).all()

            for goods_item in goods_id_items:

                error_num = 0
                success_num = 0
                cancelled_num = 0
                crawl_start_time = time.time()

                list_goods_items = db.session.query(TBDatasets).filter(
                    TBDatasets.main_goods_id == goods_item.id,
                    TBDatasets.is_match == True,
                    TBDatasets.shop_type == ShopType.OFFCIAL.value,
                    TBDatasets.detail_task_status == CrawlStatus.WAITING.value,
                ).order_by(TBDatasets.lowest_price.asc()).all()

                print(f"当前主商品id：{goods_item.id}，有效列表商品:{len(list_goods_items)}")

                for idx, list_goods_item in enumerate(list_goods_items, start=1):
                    try:
                        print(f"{idx} 列表商品id:{list_goods_item.id}")

                        # 更新详情页采集任务状态
                        DatabaseService.update_detail_crawl_task_status(list_goods_item.id, CawlPlatform.TB.value,
                                                                         CrawlStatus.CRAWLING.value)
                        # 获取详情页数据
                        start_time = time.time()

                        result = service.run(list_goods_item.sku_url)

                        detail_data = TBCrawlDetailByBrowserApiService.parse_response(list_goods_item.id,
                                                                               list_goods_item.main_goods_id, result)

                        print(detail_data)
                        print(f"获取详情数据耗时：{time.time() - start_time}")

                        # 批量写入详情页
                        list_goods_item.detail_img_urls = detail_data['detail_img_urls']
                        list_goods_item.specifications = detail_data['specifications']
                        DatabaseService.write_detail_datasets('tb', detail_data['detail_datasets'])
                        db.session.add(list_goods_item)
                        db.session.commit()

                        cost_time = time.time() - start_time

                        # 爬取结束再次更新任务状态

                        DatabaseService.update_detail_crawl_task_status(list_goods_item.id, CawlPlatform.TB.value,
                                                                        CrawlStatus.FINISHED.value)
                        success_num += 1

                        print(f"当前爬取第{idx}个，任务: {list_goods_item.id} 淘宝详情页采集成功 耗时:{cost_time}")

                        # 判断当前对应规格数据是否有匹配的商品，若有则跳出当前主商品的循环


                        if idx % 5 == 0:
                            time.sleep(random.uniform(100, 600))
                        else:
                            time.sleep(random.uniform(60, 70))

                    except TBGoodsNotFoundError as e:
                        cancelled_num +=1
                        DatabaseService.update_detail_crawl_task_status(list_goods_item.id, CawlPlatform.TB.value,
                                                                        CrawlStatus.CANCELED.value, str(e))
                        print(f"当前爬取第{idx}个，任务: {list_goods_item.id} {e} ")

                    except Exception as e:
                        error_num += 1
                        print(f"当前爬取第{idx}个，任务: {list_goods_item.id} 淘宝详情页采集失败 错误:{e}")
                        DatabaseService.update_detail_crawl_task_status(list_goods_item.id, CawlPlatform.TB.value,
                                                                        CrawlStatus.FAILED.value, str(e))
                        if error_num > 10:
                            print("爬取失败超过10次，服务停止")
                            return

                        continue
            print(f"主商品{goods_item.id}共采集{len(list_goods_items)}个商品，成功：{success_num} 失败：{error_num} 取消：{cancelled_num}  耗时:{time.time() - crawl_start_time}")

        service.browser.quit()


    def jd_detail_crawl(self):
        """
        京东详情页
        """
        from app import app
        with app.app_context():
            Session = sessionmaker(bind=db.engine)
            session = Session()
            jd_goods_list_item_list = db.session.query(JDDatasets).filter(
                JDDatasets.detail_task_status != CrawlStatus.FINISHED.value,
                JDDatasets.is_match == True,
                JDDatasets.sku_url == "https://item.jd.com/6870209.html").all()

            # 测试详情页
            # https://item.jd.com/10128138578376.html
            # https://item.jd.com/100141597164.html
            # https://item.jd.com/10116348100876.html
            # https://item.jd.com/10056660476581.html
            # https://item.jd.com/10124774377990.html
            # https://item.jd.com/6870209.html

            logging.info(f"京东爬虫：共有{len(jd_goods_list_item_list)}个商品的详情页需要搜索")
            session.close()

            for idx, goods_list_item in enumerate(jd_goods_list_item_list, start=1):
                jd_crawl_detail_service = JDCrawlDetailService()
                start_time = time.time()
                try:
                    logging.info(f"京东爬虫：开始搜索第{idx}个商品")
                    if idx % 6 == 0:
                        logging.info(f"京东爬虫：暂时停止爬虫")
                        time.sleep(789)
                    jd_crawl_detail_service.run(goods_list_item)

                except JDProductRemoval as e:
                    # 转换为字典类型，并添加 sku_id
                    error_data = dict()
                    if isinstance(goods_list_item, JDDatasets):
                        goods_list_item = goods_list_item.to_dict()
                        error_data['list_goods_id'] = goods_list_item['main_goods_id']
                        error_data['sku_id'] = re.search(r"(\d+)", goods_list_item['sku_url']).group(1)
                        error_data['error'] = str(e)
                        error_data['platform'] = CawlPlatform.JD.value
                        error_data['sku_url'] = goods_list_item['sku_url']
                        error_data['specification'] = "暂无"
                        error_data['sales'] = goods_list_item['number_of_payments']
                        error_data['main_img_url'] = goods_list_item['main_img_url']

                    data_list = list()
                    data_list.append(error_data)
                    DatabaseService.write_detail_datasets("jd", data_list)
                    logging.info(e)

                    # TODO 少了一步，更改 JDDatasets 的状态，详情图也没有写入
                    DatabaseService.update_jd_detail_search_is_finished(goods_list_item, [])

                except Exception as e:
                    logging.info(e)

