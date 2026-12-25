import pandas as pd

# 定义Excel文件路径
file_path = "image_urls.xlsx"

# 初始化一个空的 DataFrame
df = pd.DataFrame()

# 假设这些是你要添加的 URL 数组
new_urls = [
    'https://example.com/image1.png', 'https://example.com/image2.png', 'https://example.com/image3.png'
]

# 动态生成列名，假设数组长度是 n，列名为 Image URL 1, Image URL 2, ...
columns = [f"Image URL {i+1}" for i in range(len(new_urls))]

# 将 new_urls 数组作为一行添加到 DataFrame
new_row = pd.DataFrame([new_urls], columns=columns)

# 使用 concat 拼接 DataFrame
df = pd.concat([df, new_row], ignore_index=True)

# 将 DataFrame 保存到 Excel 文件
df.to_excel(file_path, index=False)

print(f"数据已保存到 {file_path}")
