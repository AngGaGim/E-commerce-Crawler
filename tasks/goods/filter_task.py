import logging
import time
from celery import shared_task
from services.filter_service import FilterService
logger = logging.getLogger(__name__)


@shared_task(queue='filter_datasets')
def filter_all_tbdatasets_task():
    """
    异步过滤列表数据
    :return:
    """
    print('filter tb datasets tasks started')
    FilterService().run('tb')

@shared_task(queue='filter_datasets')
def filter_all_jddatasets_task():
    """
    异步过滤列表数据
    :return:
    """
    print('filter jd datasets tasks started')

    FilterService().run('jd')

@shared_task
def filter_datasets_task():
    '''
    根据goods_id过滤
    '''

