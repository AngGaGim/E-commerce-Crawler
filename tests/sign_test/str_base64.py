import base64

# Base64 编码的字符串（可能缺少填充）
encoded_str = "WRRdN1VcQJxdGW"

# 如果 Base64 字符串的长度不是 4 的倍数，手动添加适当的填充
padding = len(encoded_str) % 4
if padding != 0:
    encoded_str += '=' * (4 - padding)

# 进行 Base64 解码
decoded_bytes = base64.b64decode(encoded_str)

# 将解码后的字节转换为字符串（如果内容是可打印的文本）
decoded_str = decoded_bytes.decode('utf-8', errors='ignore')

# 打印解码后的结果
print("解码后的内容:", decoded_str)
