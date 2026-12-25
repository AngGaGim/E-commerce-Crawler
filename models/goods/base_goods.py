from extensions.ext_database import db
from models.types import StringUUID
from enum import Enum


class CawlPlatform(Enum):
    """爬取平台类型"""

    TB = 'tb'
    JD = 'jd'
    pdd = 'pdd'


class ShopType(Enum):
    """店铺类型"""

    PERSONAL = '个人'
    OFFCIAL = '官方'
    SELF_OPERATED = '平台自营'


class CrawlStatus(Enum):
    """Crawl status enumeration."""

    WAITING = 'waiting'  # 等待中
    CRAWLING = 'crawling'  # 正在爬取
    FINISHED = 'finished'  # 爬取结束
    FAILED = 'failed'  # 爬取失败
    CANCELED = 'canceled'  # 爬取取消

    def __str__(self):
        """Return the string representation of the enum."""
        return self.name

    @classmethod
    def is_terminal(cls, status):
        """Check if the status is a terminal state."""
        return status in {cls.FAILED.value, cls.CANCELED.value}


class CrawlType(Enum):
    PICTURE = 'picture'  # 图片搜索
    SHOP = 'shop'  # 店铺搜索
    SEARCH = 'search'  # 搜索页面搜索


class BaseSheetToDatabaseEnum(Enum):
    """提供通用的查询表头与数据表字段功能"""

    def __init__(self, label, index):
        self.label = label  # 表头的名称
        self.index = index  # 列索引

    @classmethod
    def get_column_index(cls, column_name):
        """根据列名称返回列索引"""
        for column in cls:
            if column.label == column_name:
                return column.index
        return None  # 如果没有找到匹配的列名称

    @classmethod
    def get_column_label(cls, index):
        """根据列索引返回列名称"""
        for column in cls:
            if column.index == index:
                return column.label
        return None  # 如果没有找到匹配的列索引

class BaseTask(db.Model):
    """主表抽象类:各平台爬取结果存储表"""

    __abstract__ = True  # 表示该类不会创建表格

    id = db.Column(StringUUID, primary_key=True, server_default=db.text('uuid_generate_v4()'), comment='唯一标识ID')

    # 商品相关字段，包含商品id和名称
    goods_id = db.Column(StringUUID, nullable=False, comment='商品ID')
    name = db.Column(db.String(255), nullable=False, comment='商品名称')
    platform = db.Column(db.String(50), nullable=False, comment='任务类型')

    # 文字搜索存储字段
    filtered_names = db.Column(db.JSON, nullable=True,
                               comment='商品名称优化列表，组合搜索关键词，使用（最大次数-1）索引即为当前搜索关键词')
    current_search_name = db.Column(db.String(255), nullable=True, comment='搜索关键词，用于搜索页面/店铺搜索方式')
    current_match_name = db.Column(db.String(255), nullable=True, comment='匹配关键词，用于标题相似度匹配')

    # 搜索类型字段
    search_type = db.Column(db.String(25), nullable=True, comment='搜索类型：图片搜索、搜索页面、店铺搜索')

    # 最终定价商品数据
    result_id = db.Column(StringUUID,nullable=True,comment='定价参考数据查询id，即datasets.id')


    status = db.Column(db.String(25), nullable=False, server_default=CrawlStatus.WAITING.value, comment='采集状态')

    # 爬虫重试字段及耗时
    # 重试则创建新记录
    retries = db.Column(db.Integer, nullable=False, default=1, comment='爬虫重试次数')
    cost_time = db.Column(db.Integer, nullable=False, comment='爬取耗时', server_default=db.text('0'))

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), onupdate=db.text('now()'),
                           comment='更新时间')

    # 错误日志字段，保存爬取过程中的错误信息
    error = db.Column(db.Text, nullable=True, comment='错误日志，记录爬取时发生的错误')


class BaseDatesets(db.Model):
    """子表抽象类：各平台搜索结果存储表"""
    __abstract__ = True
    id = db.Column(StringUUID, primary_key=True, server_default=db.text('uuid_generate_v4()'), comment='唯一标识ID')
    main_goods_id = db.Column(StringUUID, nullable=False, comment='主商品表主键id')
    num = db.Column(db.Integer, nullable=False, comment='索引值，用于条件筛选取数')

    title = db.Column(db.String(255), nullable=False, comment='商品标题')
    main_img_url = db.Column(db.Text, nullable=True, comment='商品主图链接')
    sku_url = db.Column(db.Text, nullable=False, comment='商品详情页链接')
    detail_img_urls = db.Column(db.JSON, nullable=True, comment='商品详情图链接')
    specifications = db.Column(db.JSON, nullable=True, comment='商品详情参数信息')


    number_of_payments = db.Column(db.String(50), nullable=True, comment='列表付款人数')
    activity_tags = db.Column(db.String(50), nullable=True, comment='活动标签')
    goods_tags = db.Column(db.String(255), nullable=True, comment='商品标签')
    shipping_location = db.Column(db.String(20), nullable=True, comment='发货地')

    shop_name = db.Column(db.String(50), nullable=False, comment='店铺名')
    shop_url = db.Column(db.Text, nullable=False, comment='店铺链接')
    shop_type = db.Column(db.String(25), nullable=True, comment='店铺类型')
    shop_class = db.Column(db.String(25), nullable=True, comment='店铺等级')


    lowest_price = db.Column(db.Numeric(10, 2), nullable=False, comment='最低价(搜索页面显示的价格)')

    below_supply_price1 = db.Column(db.Boolean, nullable=True, comment='是否低于供货价*0.5')
    below_supply_price2 = db.Column(db.Boolean, nullable=True, comment='是否低于供货价*1.03')
    is_same_brand = db.Column(db.Boolean, nullable=True, comment='是否相同品牌')

    title_sim = db.Column(db.Numeric(10, 2), nullable=True, comment='标题相似度')
    img_sim = db.Column(db.Numeric(10, 2), nullable=True, comment='图片相似度')

    is_match = db.Column(db.Boolean, nullable=True, comment='是否匹配')


    detail_task_status = db.Column(db.String(20), comment='列表采集状态',nullable=True)

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), onupdate=db.text('now()'),
                           comment='更新时间')

    # 错误日志字段，保存爬取过程中的错误信息
    error = db.Column(db.Text, nullable=True, comment='错误日志，记录爬取时发生的错误')

    def to_dict(self):

        result = {column.name: getattr(self, column.name) for column in self.__table__.columns}

        return result


class BaseDetailDatasets(db.Model):

    __abstract__ = True
    id = db.Column(StringUUID, primary_key=True, server_default=db.text('uuid_generate_v4()'), comment='唯一标识ID')
    list_goods_id = db.Column(StringUUID, nullable=False, comment='列表商品表主键id')
    main_img_url = db.Column(db.Text, comment='搜索主图链接', nullable=True)
    specification = db.Column(db.String(255), comment='规格', nullable=True)

    sales = db.Column(db.String(50), nullable=True, comment='销量')
    platform = db.Column(db.String(50), nullable=False, comment='平台')
    sku_id = db.Column(db.Text, nullable=False, comment='sku_id')
    sku_url = db.Column(db.Text, nullable=False, comment='详情页链接')


    retail_price = db.Column(db.Numeric(10, 2), nullable=True, comment='零售价(详情页面)')
    net_price = db.Column(db.Numeric(10, 2), nullable=True, comment='到手价(详情页面)')

    is_same_spec = db.Column(db.Boolean, nullable=True, comment='是否规格相同')
    img_sim = db.Column(db.Numeric(10, 2), nullable=True, comment='图片相似度')
    is_match = db.Column(db.Boolean, nullable=True, comment='是否匹配')

    cost_time = db.Column(db.Integer, nullable=True, comment='匹配耗时')

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), onupdate=db.text('now()'),
                           comment='更新时间')
    error = db.Column(db.Text, nullable=True, comment='错误日志，记录爬取时发生的错误')

    def to_dict(self):
        result = {column.name: getattr(self, column.name) for column in self.__table__.columns}
        return result