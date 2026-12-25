from celery.utils.log import get_task_logger

import app

logger = get_task_logger(__name__)


@app.celery.task(queue='cookies')
def check_cookie_tasks():
    """
    检查cookie有效性
    """
    pass
