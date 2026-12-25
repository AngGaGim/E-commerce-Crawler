from models.goods.base_goods import *
from extensions.ext_database import db
from sqlalchemy import exists
from sqlalchemy.ext.hybrid import hybrid_property


class GoodsSheetToDBColumns(BaseSheetToDatabaseEnum):
    """ 商品信息与goods表字段的枚举 """

    name = ('商品名称', 'A')
    brand = ('商品品牌', 'C')
    category = ('商品类目', 'G')
    sku_id = ('商品条码', 'J')
    attributes = ('属性', 'L')
    supply_price = ('供货价', 'N')
    retail_price = ('零售价', 'P')
    main_img_url = ('主图链接', 'S')


class DatasetsToDBColumns(BaseSheetToDatabaseEnum):
    """查询表表头与数据表字段的枚举"""
    sku_id = ('主商品条码', 'A')
    title = ('商品标题', 'B')
    lowest_price = ('列表页价格', 'C')
    net_price = ('到手价', 'D')
    retail_price = ('零售价', 'E')
    sku_url = ('详情页', 'F')
    main_img_url = ('主图', 'G')
    shop_name = ('店铺名', 'H')
    shop_type = ('店铺类型', 'I')
    created_at = ('创建时间', 'J')
    is_same_brand = ('是否相同品牌', 'K')
    below_supply_price = ('是否低于供货价', 'L')
    sales = ('销量', 'N')
    shop_url = ('店铺链接', 'M')


class PricingSheetToDBColumns(BaseSheetToDatabaseEnum):
    """定价表表头与数据表字段的枚举"""

    # 主商品信息
    goods_id = ('商品ID', 'A')
    sku_id = ('商品条码', 'B')
    name = ('商品名称', 'C')
    brand = ('品牌', 'D')
    main_img_url = ('主图链接', 'F')
    supply_price = ('供货价', 'G')

    # 京东信息
    jd_title = ('商品标题', 'I')
    jd_main_img_url = ('主图链接', 'J')
    jd_net_price = ('到手价', 'L')
    jd_retail_price = ('零售价', 'M')
    jd_sales = ('销量', 'N')
    jd_shop = ('店铺名', 'O')
    jd_sku_url = ('商品详情链接', 'P')

    # 淘宝信息
    tb_title = ('商品标题', 'R')
    tb_main_img_url = ('主图链接', 'S')
    tb_net_price = ('到手价', 'U')
    tb_retail_price = ('零售价', 'V')
    tb_sales = ('销量', 'W')
    tb_shop = ('店铺名', 'X')
    tb_shop_type = ('店铺类型', 'Y')
    tb_sku_url = ('商品详情链接', 'Z')
    tb_lowest_price = ('列表页价格', 'AA')


class DetailDatasets(BaseDetailDatasets):
    __tablename__ = 'detail_datasets'


class Goods(db.Model):
    '''
    商品名称表
    '''
    __tablename__ = 'goods'
    __table_args__ = (
        db.PrimaryKeyConstraint("id", name="goods_pkey"),
    )

    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'), comment='ID')
    sku_id = db.Column(db.String(50), comment='商品条码', nullable=False)
    name = db.Column(db.String(255), comment='商品名称', nullable=False)
    brand = db.Column(db.String(50), comment='商品品牌', nullable=False)
    category = db.Column(db.String(20), comment='商品类目', nullable=True)
    main_img_url = db.Column(db.Text, comment='搜索主图链接', nullable=False)

    attributes = db.Column(db.String(255), comment='属性', nullable=True)
    supply_price = db.Column(db.Numeric(10, 2), comment='供货价', nullable=False)
    retail_price = db.Column(db.Numeric(10, 2), comment='零售价', nullable=False)

    jd_task_status = db.Column(db.String(20), comment='京东列表采集状态', nullable=True)
    tb_task_status = db.Column(db.String(20), comment='淘宝列表采集状态', nullable=True)

    # platforms = db.Column(db.JSON, comment='采集的平台', nullable=True)

    # jd_task_status = db.Column(db.String(20), comment='京东任务状态', nullable=True)
    # tb_task_status = db.Column(db.String(20), comment='淘宝任务状态', nullable=True)
    # pdd_task_status = db.Column(db.String(20), comment='拼多多任务状态', nullable=True)

    # jd_task_id = db.Column(StringUUID, comment='京东完成任务id', nullable=True)
    # tb_task_id = db.Column(StringUUID, comment='淘宝完成任务id', nullable=True)
    # pdd_task_id = db.Column(StringUUID, comment='拼多多完成任务id', nullable=True)

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), onupdate=db.text('now()'),
                           comment='更新时间')

    error = db.Column(db.Text, nullable=True, comment='错误日志')

    @hybrid_property
    def is_completed(self):
        if not self.platforms:
            return False

        # 定义平台与状态的映射
        platform_status_map = {
            'jd': self.jd_task_status,
            'tb': self.tb_task_status,
            'pdd': self.pdd_task_status
        }

        # 遍历平台并检查任务状态
        for platform in self.platforms:
            # 获取当前平台的状态
            task_status = platform_status_map.get(platform)
            # 如果当前平台的任务没有完成，返回 False
            if task_status != 'completed':
                return False

        # 如果所有平台的任务都已完成，返回 True
        return True

    def to_dict(self):
        return {
            'goods_id': self.id,
            'sku_id': self.sku_id,
            'name': self.name,
            'brand': self.brand,
            'category': self.category,
            'main_img_url': self.main_img_url,
            'attributes': self.attributes,
            'supply_price': self.supply_price,
            'retail_price': self.retail_price,
        }

    def to_excel_dict(self):
        def extract_datasets(datasets, platform_prefix):
            """ 提取平台数据并自动加上前缀 """
            result = {
                f'{platform_prefix}_title': datasets.get('title'),
                f'{platform_prefix}_main_img_url': datasets.get('main_img_url'),
                f'{platform_prefix}_net_price': datasets.get('net_price'),
                f'{platform_prefix}_retail_price': datasets.get('retail_price'),
                f'{platform_prefix}_shop': datasets.get('shop_name'),
                f'{platform_prefix}_sku_url': datasets.get('sku_url'),
                f'{platform_prefix}_sales': datasets.get('sales'),
                f'{platform_prefix}_lowest_price': datasets.get('lowest_price')
            }

            if platform_prefix == CawlPlatform.TB.value:
                result.update({'tb_shop_type': datasets.get('shop_type')})

            return result

        # 获取京东和淘宝的数据
        # jd_datasets = self.get_datasets_temp(JDDatasets)
        tb_datasets = self.get_datasets_temp(TBDatasets)

        # jd_datasets = self.get_datasets(JDTask, JDDatasets, self.jd_task_id)
        # tb_datasets = self.get_datasets(TBTask, TBDatasets, self.tb_task_id)

        # 构建最终结果字典
        result = {
            # 主商品信息
            'sku_id': self.sku_id,
            'name': self.name,
            'brand': self.brand,
            'main_img_url': self.main_img_url,
            'supply_price': self.supply_price,
        }

        # 添加京东和淘宝的数据
        # result.update(extract_datasets(jd_datasets, 'jd'))
        result.update(extract_datasets(tb_datasets, 'tb'))

        return result

    def get_datasets_temp(self, dataset_model):
        record = db.session.query(dataset_model).filter(dataset_model.goods_id == self.id,
                                                        # 过滤个人店铺
                                                        dataset_model.shop_type == ShopType.OFFCIAL.value,
                                                        # 过滤品牌
                                                        dataset_model.is_same_brand == True

                                                        ).order_by(
            dataset_model.lowest_price).first()
        if not record:
            return {}
        return record.to_dict()

    def get_datasets(self, task_model, dataset_model, task_id, task_status=CrawlStatus.FINISHED.value):
        # 获取任务记录
        task = db.session.query(task_model.result_id).filter(
            task_model.id == task_id,
            task_model.status == task_status
        ).first()

        if not task:
            # 如果没有找到任务记录，返回适当的错误信息或默认值
            return {"error": f"{task_model.__name__} not found or task is not successful"}

        result_id = task.result_id

        # 获取与 result_id 关联的数据集
        datasets = db.session.query(dataset_model).filter(
            dataset_model.id == result_id
        ).first()

        if not datasets:
            # 如果没有找到数据集记录，返回适当的错误信息或默认值
            return {"error": f"{dataset_model.__name__} not found for the result_id"}

        # 返回数据集的字典表示
        return datasets.to_dict()


class CrawlTask(BaseTask):
    __tablename__ = 'crawl_tasks'
    __table_args__ = (
        db.PrimaryKeyConstraint("id", name="crawl_tasks_pkey"),
        db.Index('idx_goods_id', 'goods_id'),
        db.Index('idx_search_type', 'search_type'),
        db.Index('idx_status', 'status'),
    )


class JDDatasets(BaseDatesets):
    __tablename__ = 'jd_datasets'


class TBDatasets(BaseDatesets):
    __tablename__ = 'tb_datasets'


class PDDDatasets(BaseDatesets):
    __tablename__ = 'pdd_datasets'


class Cookies(db.Model):
    '''
    商品名称表
    '''
    __tablename__ = 'cookies'
    __table_args__ = (
        db.PrimaryKeyConstraint("id", name="cookies_pkey"),
    )

    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'), comment='ID')
    platform = db.Column(db.String(50), comment='平台', nullable=False)
    cookie = db.Column(db.Text, comment='cookie', nullable=False)
    token = db.Column(db.Text, comment='token', nullable=True)
    valid = db.Column(db.Boolean, comment='有效性', nullable=False)

    account = db.Column(db.String(255), comment='账号', nullable=True)

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, server_default=db.text('now()'), onupdate=db.text('now()'),
                           comment='更新时间')

    error = db.Column(db.Text, nullable=True, comment='错误日志')


class PricingDatasetJD(db.Model):
    __tablename__ = 'PricingDatasetsJD'
    __table_args__ = (
        db.PrimaryKeyConstraint("id", name="pricing_datasets_pkey_jd"),
    )

    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'), comment='ID')
    goods_id = db.Column(db.String(255), comment='商品编号', nullable=False)
    j_goods_name = db.Column(db.String(255), comment='商品名称', nullable=False)
    j_goods_shop_url = db.Column(db.String(255), comment='旗舰店链接', nullable=True)
    j_goods_price = db.Column(db.String(255), comment='旗舰店价格', nullable=True)
    j_goods_number = db.Column(db.String(255), comment='旗舰店商品销售数', nullable=True)


class PricingDatasetTB(db.Model):
    __tablename__ = 'PricingDatasetsTB'
    __table_args__ = (
        db.PrimaryKeyConstraint("id", name="pricing_datasets_pkey_tb"),
    )

    id = db.Column(StringUUID, server_default=db.text('uuid_generate_v4()'), comment='ID')
    goods_id = db.Column(db.String(255), comment='商品编号', nullable=False)
    t_goods_shop_url = db.Column(db.String(255), comment='旗舰店链接', nullable=True)
    t_goods_price = db.Column(db.String(255), comment='旗舰店价格', nullable=True)
    t_goods_number = db.Column(db.String(255), comment='旗舰店商品销售数', nullable=True)
    t_g_goods_shop_url = db.Column(db.String(255), comment='金冠店链接', nullable=True)
    t_g_goods_price = db.Column(db.String(255), comment='金冠店价格', nullable=True)
    t_g_goods_number = db.Column(db.String(255), comment='金冠店销售数', nullable=True)
    t_b_goods_shop_url = db.Column(db.String(255), comment='蓝冠店链接', nullable=True)
    t_b_goods_price = db.Column(db.String(255), comment='蓝冠店价格', nullable=True)
    t_b_goods_number = db.Column(db.String(255), comment='蓝冠店销售数', nullable=True)
