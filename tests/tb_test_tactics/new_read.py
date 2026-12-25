import os

import pandas as pd

# 读取 Excel 文件
df = pd.read_excel('E:\\_03_MyGame\\git\\price-comparator\\tests\\tb_test_tactics\\test_brand_and_price.xlsx')

# 获取第一行
row = df.iloc[:, 0]

data = list()
for r in row:
    data.append(dict(r))

# 打印第一行数据
print(data)

# 将数据转换为 DataFrame
df = pd.DataFrame(data)

# 指定文件路径
file_path = 'output.xlsx'

# 检查 Excel 文件是否已存在
if os.path.exists(file_path):
    # 如果文件存在，读取现有的 Excel 文件并追加新的数据
    existing_df = pd.read_excel(file_path)
    # 将现有数据和新的数据合并
    df = pd.concat([existing_df, df], ignore_index=True)

# 保存 DataFrame 到 Excel 文件
df.to_excel(file_path, index=False)

print(f"数据已保存到 {file_path}")