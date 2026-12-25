import pandas as pd

def leave():
    # 读取 Excel 文件
    file_path = 'E:\\_03_MyGame\\git\\price-comparator\\tests\\tb_test_tactics\\test_brand_and_price2.xlsx'  # 请替换为你的文件路径
    df = pd.read_excel(file_path)

    # 假设需要检查的列名是 'status'
    # 计算 "删除" 占比
    total_count = len(df)  # 总行数
    deleted_count = df[df['该商品是否会被过滤'] == '删除'].shape[0]  # '删除' 的数量
    deleted_percentage = (deleted_count / total_count) * 100  # 计算占比

    # 输出删除的占比
    print(f"删除的占比为: {deleted_percentage:.2f}%")

def old_brand():
    # 读取 Excel 文件
    file_path = 'E:\\_03_MyGame\\git\\price-comparator\\tests\\tb_test_tactics\\test_brand_and_price2.xlsx'  # 请替换为你的文件路径
    df = pd.read_excel(file_path)
    # 假设需要检查的列名是 'status'
    # 计算每个值的占比
    value_counts = df['是否相同品牌'].value_counts(normalize=True) * 100  # normalize=True 会返回占比，乘以100转换为百分比
    # 输出每个值的占比
    print(value_counts)

def new_brand():
    # 读取 Excel 文件
    file_path = 'E:\\_03_MyGame\\git\\price-comparator\\tests\\tb_test_tactics\\test_brand_and_price2.xlsx'  # 请替换为你的文件路径
    df = pd.read_excel(file_path)
    # 假设需要检查的列名是 'status'
    # 计算每个值的占比
    value_counts = df['新品牌判断'].value_counts(normalize=True) * 100  # normalize=True 会返回占比，乘以100转换为百分比
    # 输出每个值的占比
    print(value_counts)

def bigger_than_supply_price():
    # 读取 Excel 文件
    file_path = 'E:\\_03_MyGame\\git\\price-comparator\\tests\\tb_test_tactics\\test_brand_and_price2.xlsx'  # 请替换为你的文件路径
    df = pd.read_excel(file_path)
    # 假设需要检查的列名是 'status'
    # 计算每个值的占比
    value_counts = df['价格是否大于供货价的0.5'].value_counts(normalize=True) * 100  # normalize=True 会返回占比，乘以100转换为百分比
    # 输出每个值的占比
    print(value_counts)

if __name__ == '__main__':
    leave()
    print("==========")
    old_brand()
    print("==========")
    new_brand()
    print("==========")
    bigger_than_supply_price()