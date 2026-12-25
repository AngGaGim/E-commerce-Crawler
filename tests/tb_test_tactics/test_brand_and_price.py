import pandas as pd

from core.utils.llm import judge_goods_brand
from core.utils.load_data import write_as_excel


# def test_brand_and_price():
#     # 设置 Excel 文件路径
#     file_path = 'E:\_03_MyGame\git\price-comparator\output1.xlsx'  # 替换成你实际的文件路径
#     # 使用 pandas 读取 Excel 文件
#     df = pd.read_excel(file_path, sheet_name="淘宝查询表")
#
#     # 遍历每一行并读取每个数据
#     store_final_data = list()
#
#     for index, row in df.iterrows():
#         str1 = "{"
#         gonghuojia = ""
#         is_brand = ""
#         is_higher_price = ""
#         # 输出当前行的索引和值
#         for column, value in row.items():
#             if column == '主商品条码':
#                 find_value = find(value)
#                 gonghuojia = find_value[1]
#             if column == "商品标题":
#                 title = value
#                 is_brand = judge_goods_brand(find_value[0], title)
#             if column == "列表页价格":
#                 if float(find_value[1]) * 0.5 < float(value):
#                     is_higher_price = False
#                 else:
#                     is_higher_price = True
#             str1 += column
#             str1 += ": "
#             str1 += str(value)
#             str1 += ","
#         str1 += "新的品牌判断"
#         str1 += ": "
#         str1 += str(is_brand)
#         str1 += ","
#
#         str1 += "供货价"
#         str1 += ": "
#         str1 += str(gonghuojia)
#         str1 += ","
#
#         str1 += "价格是都低于50%"
#         str1 += ": "
#         str1 += str(is_higher_price)
#
#         str1 += "}"
#         print(str1)
#         store_final_data.append(str1)
#     return store_final_data

def find(target_id):

    # 设置 Excel 文件路径
    file_path = 'E:\\_03_MyGame\\git\\price-comparator\\storage\\example\\search.xlsx'  # 替换成你实际的文件路径
    # 使用 pandas 读取 Excel 文件，不将第一行当作表头
    df = pd.read_excel(file_path, header=None)
    # 查找第6列符合某条件的行，假设条件是值大于50
    # 注意：df.iloc[:, 5] 表示第6列的列名
    filtered_id = df.iloc[:, 9]
    filtered_price = df.iloc[:, 13]
    filtered_brand = df.iloc[:, 2]

    for id, price, brand in zip(filtered_id, filtered_price, filtered_brand):
        if str(id) == str(target_id):
            return (brand, price)

def test_brand_and_price():
    file_path = 'E:\_03_MyGame\git\price-comparator\output.xlsx'  # 替换成你实际的文件路径
    df = pd.read_excel(file_path, sheet_name="淘宝查询表")


    # 遍历每一行并读取每个数据
    for index, row in df.iterrows():
        store_final_data = list()
        # 输出当前行的索引和值
        goods = dict()
        gonghuojia = ""
        is_brand = ""
        is_higher_price = ""
        is_delete = "保留"
        for column, value in row.items():
            print(column, value)
            goods[column] = value

            if column == '主商品条码':
                find_value = find(value)
                gonghuojia = find_value[1]
            if column == "商品标题":
                title = value
                is_brand = judge_goods_brand(find_value[0], title)
                if str(is_brand) == "False":
                    is_delete = "删除"
            if column == "列表页价格":
                if float(find_value[1]) * 0.5 < float(value):
                    is_higher_price = "大于"
                else:
                    is_higher_price = "小于"
                    is_delete = "删除"

        store_final_data.append({"主商品条码": goods['主商品条码'],
                                 "到手价": goods['到手价'],
                                 "零售价": goods['零售价'], "详情页": goods['详情页'],
                                 "主图": goods['主图'],
                                 "创建时间": goods['创建时间'],
                                 "店铺链接": goods['店铺链接'],
                                 "销量": goods['销量'],

                                 "店铺名": goods['店铺名'], "店铺类型": goods['店铺类型'],
                                 "列表页价格": goods['列表页价格'], "供货价": gonghuojia,
                                 "是否低于供货价": goods['是否低于供货价'],
                                 "价格是否大于供货价的0.5": is_higher_price,
                                 "商品标题": goods['商品标题'],
                                 "是否相同品牌": goods['是否相同品牌'], "新品牌判断": is_brand,
                                 "该商品是否会被过滤": is_delete,})
        write_as_excel(store_final_data, "test_brand_and_price2.xlsx")


if __name__ == '__main__':
    test_brand_and_price()
