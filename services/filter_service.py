import os
import time

from extensions.ext_database import db
from models.goods.goods import TBDatasets, JDDatasets, CawlPlatform, ShopType, Goods
import requests
import json
from decimal import Decimal
from core.utils.image_comparator import ImageComparator


class FilterService:

    def run(self, platform):
        list_goods_item_list = []

        # 获取未匹配的数据
        if platform == CawlPlatform.TB.value:
            list_goods_item_list = db.session.query(TBDatasets).filter(TBDatasets.is_match == None).order_by(
                TBDatasets.created_at).all()
            self.filter_tb(list_goods_item_list)
        elif platform == CawlPlatform.JD.value:
            list_goods_item_list = db.session.query(JDDatasets).filter(JDDatasets.is_match == None).order_by(
                JDDatasets.created_at).all()
            print(f"查询到待处理的京东列表数据数：{len(list_goods_item_list)}")
            self.filter_jd(list_goods_item_list)

    def filter_jd(self, list_goods_item_list):

        match_msg = ""

        main_goods_item_dict = {}
        for idx, item in enumerate(list_goods_item_list, start=1):

            print(f"【{idx}】 id：{item.id}")
            main_goods_item = main_goods_item_dict.get(item.main_goods_id, None)
            if main_goods_item is None:
                main_goods_item = db.session.query(Goods).filter(
                    Goods.id == item.main_goods_id).first()
                main_goods_item_dict[item.main_goods_id] = main_goods_item

            # 获取店铺类型
            if item.shop_type == ShopType.OFFCIAL.value or item.shop_type == ShopType.SELF_OPERATED.value:
                origin_brand = main_goods_item.brand
                is_same_brand = FilterService.brand_match(brand=origin_brand, goods_title=item.title)
                if 'True' in is_same_brand or 'Unknown' in is_same_brand or is_same_brand == True:
                    item.is_match = True
                    item.is_same_brand = True
                    match_msg = "【匹配成功】"
                else:
                    item.is_match = False
                    item.is_same_brand = False
                    match_msg = "【过滤】品牌名不一致"

            else:
                item.is_match = False

            print(f"【jd】 处理第{idx}条  {match_msg}",)
            db.session.add(item)
            db.session.commit()

    def filter_tb(self, list_goods_item_list):

        match_msg = ""

        main_goods_item_dict = {}
        for idx, item in enumerate(list_goods_item_list, start=1):

            print(f"【{idx}】 id：{item.id}")
            main_goods_item = main_goods_item_dict.get(item.main_goods_id, None)
            if main_goods_item is None:
                main_goods_item = db.session.query(Goods).filter(
                    Goods.id == item.main_goods_id).first()
                main_goods_item_dict[item.main_goods_id] = main_goods_item

            # 获取主商品供应价
            supply_price = main_goods_item.supply_price
            # 判断列表价格>供应价*0.5
            is_below_supply_price1 = True if item.lowest_price < supply_price * Decimal(0.5) else False
            item.below_supply_price1 = is_below_supply_price1

            print(f"1. 列表价:{item.lowest_price},供应价:{supply_price} 列表价<供应价*0.5:{is_below_supply_price1}")

            # 低于供应价*0.5过滤掉
            if is_below_supply_price1:
                item.is_match = False
                match_msg = "【过滤】列表价<供应价*0.5==True"
            else:
                print(f"2. 店铺: {item.shop_type}")
                # 个人店判断 价格<供货价*1.03
                if item.shop_type == ShopType.PERSONAL.value:
                    is_below_supply_price2 = True if item.lowest_price < supply_price * Decimal(1.3) else False
                    print(
                        f"2-1. 列表价:{item.lowest_price},供应价:{supply_price} 列表价<供应价*1.3:{is_below_supply_price2}")
                    # 若比供货价高则过滤
                    if is_below_supply_price2 == False:
                        item.below_supply_price2 = is_below_supply_price2
                        item.is_match = False
                        match_msg = "【过滤】个人店铺列表价<供应价*1.3 == False"

                # 判断品牌是否一致
                origin_brand = main_goods_item.brand
                # try:
                is_same_brand = FilterService.brand_match(brand=origin_brand, goods_title=item.title)
                # except Exception as e:
                #     print(e)
                #     continue

                if 'True' in is_same_brand or 'Unknown' in is_same_brand or is_same_brand == True:
                    item.is_match = True
                    item.is_same_brand = True
                    match_msg = "【匹配成功】"
                else:
                    item.is_match = False
                    item.is_same_brand = False
                    match_msg = "【过滤】品牌名不一致"

            print(f"【tb】 处理第{idx}条  {match_msg}",)
            db.session.add(item)
            db.session.commit()

    @staticmethod
    def calculate_img_sim(origin_main_img_url, target_img_url):
        try:
            start_time = time.time()
            similarity_score = ImageComparator.calculate_img_sim(origin_main_img_url, target_img_url)
            end_time = time.time()
            print(
                f"主商品:{origin_main_img_url},目标商品:{target_img_url},相似度:{similarity_score},耗时:{end_time - start_time}")
        except Exception as e:
            print(e)
            return float(0)

        return float(similarity_score)

    @staticmethod
    def brand_match(brand, goods_title) -> bool:

        '''
        判断是否为该品牌的商品
        :param brand: 品牌名
        :param goods_title: 商品名称
        :return:
        '''
        # 大模型提取
        headers = {
            'Authorization': os.environ["FILTER_API_KEY"],

            "Content-Type": "application/json"
        }
        data = {
            "model": "gpt-4o",
            # "model": "qwen2.5-32b-instruct",
            "messages": [
                {
                    "role": "system",
                    "content": """
                            我给你一个商品的品牌名符串和一个商品名称的列表，请你判断一下，该商品是否是该品牌的，不是就返回 False，是就返回 True，不确定就返回 Unknown。
                            也有一种可能该商品没有显示品牌，如果出现这种情况就返回 Unknown
                            比如我给你的品牌名是：Gucci，商品名称是：男包真皮大容量手提包新款商务包男士鳄鱼纹牛皮公文包，你就返回 Unknown
                            比如我给你的品牌名是：Gucci，商品名称是：轻奢新款 特价好物推荐 高级感轻奢手提单肩斜挎包现货包邮休闲包，你就返回 Unknown
                            比如我给你的品牌名是：Gucci，商品名称是：Polo Ralph Lauren×包先生限量合作款 Polo ID 牛皮革大号单肩包，你就返回 False
                            比如我给你的品牌名是：Gucci，商品名是：GUCCI古驰GG Marmont系列超迷你手袋单肩包，你就返回 True
                            比如我给你的品牌名是：COACH，商品名是：LV哥在美国.国内现货不用等』Coach女包专区水桶托特手提袋马鞍包，你就返回 True
                            比如我给你的品牌名是：COACH，商品名是：Zoey加拿大蔻驰Coach新款Eliza时尚单肩腋下包，你就返回 True
                            比如我给你的品牌名是：COACH，商品名是：高档今年流行迷你托特包包女春夏2024新款高级质感法式小众手提斜，你就返回 False
                            比如我给你的品牌名是：COACH，商品名是：香港奥莱女包代购 奥莱新款 Eliza 腋下包金属扣单肩手提女包，你就返回 False
                            你要注意：我提供的品牌名是英文的，但是你获得的商品名称可能是中文的，这个需要你自己去判断。
                            不用解释原因。直接给我返回 True、False或者Unknown
                        """
                },
                {
                    "role": "user",
                    "content": brand + ", " + goods_title
                }
            ]
        }
        url = "https://api.weta.one/v1/chat/completions"
        # url = "https://api.oneai.art/v1/chat/completions"
        res = requests.post(url, headers=headers, data=json.dumps(data))
        res.raise_for_status()
        result = json.loads(res.text)
        result = result['choices'][0]['message']['content']
        print(f"{brand},{goods_title} 品牌匹配结果: {result}")

        return result
