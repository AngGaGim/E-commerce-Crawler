import random
import time


def random_sleep():
    sleep_time = random.uniform(8, 20)  # 生成一个 10 到 20 秒之间的随机数
    time.sleep(sleep_time)  # 睡眠指定的时间
    return sleep_time