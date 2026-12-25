import logging
import time
import datetime
from celery import shared_task
from services.craw_service import CrawlService


logger = logging.getLogger(__name__)


@shared_task(queue='list_crawl')
def tb_crawl_task():


    CrawlService().tb_crawl()


@shared_task(queue='detail_crawl')
def tb_detail_crawl_task():

    CrawlService().tb_detail_crawl()
