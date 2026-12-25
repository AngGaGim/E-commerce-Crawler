from flask_restful import Resource, marshal, reqparse
from flask import Flask, request, jsonify
from flask import current_app as app
from controllers.console import api

from services.goods.goods_task_service import GoodsTaskService
from services.craw_service import CrawlService


class GoodsListApi(Resource):
    def get(self):
        '''
        批量查询多个商品的信息
        :return:
        '''
        pass


class GoodsTaskApi(Resource):
    def get(self):
        '''
        批量查询爬虫任务结果
        :return:
        '''
        goods_task_id = []

        result = GoodsTaskService.query_goods_task(goods_task_id)

        return jsonify(result)

    def post(self):
        '''
        创建商品爬虫任务
        :return:
        '''
        pass


class GoodsCrawlApi(Resource):
    def post(self):
        """ 手动启动爬虫任务 """

        # 执行异步爬虫
        # CrawlService().crawl()
        # CrawlService().tb_detail_crawl()

        from schedule.check_goods_tasks import filter_all_tbdatasets_task,filter_all_jddatasets_task
        # filter_all_tbdatasets_task.delay()
        filter_all_jddatasets_task.delay()

        from tasks.goods.tb_task import tb_crawl_task
        from tasks.goods.jd_task import jd_crawl_task

        # tb_crawl_task.delay()
        # jd_crawl_task.delay()


        return jsonify({
            'code': 0,
            "message": "success"
        })

    def delete(self):
        """ 终止指定的爬虫任务 """
        # 根据任务id停止任务

class JDGoodsCrawlApi(Resource):
    def post(self):
        c = CrawlService()
        c.jd_crawl()

class JDGoodsDetailCrawlApi(Resource):
    def post(self):
        c = CrawlService()
        c.jd_detail_crawl()


api.add_resource(JDGoodsCrawlApi, '/jd_crawl')
api.add_resource(JDGoodsDetailCrawlApi, '/jd_detail_crawl')
api.add_resource(GoodsCrawlApi, '/crawl')
api.add_resource(GoodsTaskApi, '/goods/task')
api.add_resource(GoodsListApi, '/goods/query')
