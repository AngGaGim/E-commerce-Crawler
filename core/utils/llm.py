import os
import ast
import json
import pandas as pd

import requests

def judge_goods_brand(brand: str, goods_title: str):
    '''
    判断是否为该品牌的商品
    :param brand: 品牌名
    :param goods_title: 商品名称
    :return:
    '''
    # 大模型提取
    headers = {
        'Authorization': os.environ["LLM_API_KEY"],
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

    url = "https://api.oneai.art/v1/chat/completions"
    res = requests.post(url, headers=headers, data=json.dumps(data))
    res.raise_for_status()
    result = json.loads(res.text)
    return result['choices'][0]['message']['content']

def test_judge_title():
    # 读取 Excel 文件
    file_path = 'E:\\_03_MyGame\\git\\price-comparator\\tb_excel.xlsx'  # 替换成你的文件路径
    df = pd.read_excel(file_path)
    # 获取第二列的数据（列索引从0开始，第二列的索引是1）
    second_column = df.iloc[:, 1]
    fw = open("../../judge_is_same_brand.csv", mode="a", encoding="utf-8")
    for column in second_column:
        res = judge_goods_brand(column, "COACH")
        print(column, res)
        fw.write(f"{column},{res}\n")
    fw.close()


if __name__ == '__main__':
    # res = judge_goods_title("Pinko", "【GOLF精选特卖】男包休闲百搭双肩包皮带钱包公文包斜挎包单肩包")
    # res = judge_goods_brand("COACH", "轻奢新款 特价好物推荐 高级感轻奢手提单肩斜挎包现货包邮休闲包")
    # print(res)
    # if res == "True": print("True")
    # if res == "Unknown": print("Unknown")
    # if res == "False": print("False")

    test_judge_title()
