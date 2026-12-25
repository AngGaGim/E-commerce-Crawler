from celery.utils.log import get_task_logger
from tasks.goods.filter_task import filter_all_tbdatasets_task, filter_all_jddatasets_task
from tasks.goods.tb_task import tb_crawl_task,tb_detail_crawl_task
from tasks.goods.jd_task import jd_crawl_task,jd_detail_crawl_task



import app

logger = get_task_logger(__name__)


@app.celery.task(queue='detail_crawl')
def crawl_detail_goods_tasks():
    """
    轮循爬取详情商品
    """

    tb_detail_crawl_task.delay()
    jd_detail_crawl_task.delay()

@app.celery.task(queue='list_crawl')
def crawl_list_goods_tasks():
    """
    轮循爬取列表商品
    """
    print("crawl list goods tasks start")

    tb_crawl_task.delay()
    jd_crawl_task.delay()


@app.celery.task(queue='filter_datasets')
def check_filter_datasets_tasks():
    '''
    轮询过滤列表商品
    '''
    print("check filter_datasets task start")
    filter_all_tbdatasets_task.delay()
    filter_all_jddatasets_task.delay()