
import datetime


def timestamp_to_datetime(timestamp):
    timestamp = timestamp / 1000
    dt = datetime.datetime.utcfromtimestamp(timestamp)
    return dt.strftime('%Y-%m-%d %H:%M:%S')  # Return the formatted date and time

def get_newest_timestamp(timestamp_list):
    max_ts = max(timestamp_list, key=lambda x: datetime.datetime.fromtimestamp(x / 1000))
    print(f"获取最大时间戳: {max_ts},日期:{timestamp_to_datetime(max_ts)}")
    return max_ts



# if __name__ == '__main__':
#     timestamp_list = [1701489288000,1701360000000]
#     print(get_newest_timestamp(timestamp_list))