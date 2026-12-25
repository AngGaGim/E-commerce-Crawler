from extensions.ext_database import db
from models.goods.goods import CrawlTask

class GoodsTaskService():

    @staticmethod
    def query_goods_task(goods_task_id_list: list):
        try:

            tasks = db.session.query(CrawlTask).filter(CrawlTask.goods_task_id.in_(goods_task_id_list)).all()
            return tasks

        except Exception as e:
            print(f"数据库查询失败: {e}")
            return None