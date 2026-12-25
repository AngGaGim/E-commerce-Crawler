from datetime import timedelta

from celery import Celery, Task
from flask import Flask


def init_app(app: Flask) -> Celery:
    class FlaskTask(Task):
        def __call__(self, *args: object, **kwargs: object) -> object:
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(
        app.name,
        task_cls=FlaskTask,
        broker=app.config["CELERY_BROKER_URL"],
        backend=app.config["CELERY_BACKEND"],
        task_ignore_result=True,
    )

    celery_app.conf.update(
        result_backend=app.config["CELERY_RESULT_BACKEND"],
        broker_connection_retry_on_startup=True,
    )

    celery_app.set_default()
    app.extensions["celery"] = celery_app


    imports = [
        "tasks.goods.tb_task",
        "tasks.goods.jd_task",
        "tasks.goods.filter_task",
        "schedule.check_cookies_tasks",
        "schedule.check_goods_tasks",

    ]

    beat_schedule = {
        'check_cookies_task': {
            'task': 'schedule.check_cookies_tasks.check_cookies_task',
            'schedule': timedelta(minutes=30),
        },
        # 'crawl_list_goods_task': {
        #     'task': 'schedule.check_goods_tasks.crawl_list_goods_tasks',
        #     'schedule': timedelta(seconds=30),
        # },
        # 'crawl_detail_goods_task': {
        #     'task': 'schedule.check_goods_tasks.crawl_detail_goods_tasks',
        #     'schedule': timedelta(days=1),
        # },
        'check_filter_datasets_task': {
            'task': 'schedule.check_goods_tasks.check_filter_datasets_tasks',
            'schedule': timedelta(days=1),
        }
    }
    celery_app.conf.update(
        beat_schedule=beat_schedule,
        imports=imports
    )

    return celery_app
