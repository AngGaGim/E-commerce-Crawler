import tensorflow as tf
import numpy as np
from tensorflow.keras.applications import VGG16
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.vgg16 import preprocess_input
import cv2

# 计算深度学习相似度（VGG16）
def calculate_deep_similarity(image1_path, image2_path):
    # 加载VGG16模型（不包括全连接层）
    model = VGG16(weights='imagenet', include_top=False, input_shape=(224, 224, 3))

    # 加载图片并调整大小为224x224
    img1 = image.load_img(image1_path, target_size=(224, 224))
    img2 = image.load_img(image2_path, target_size=(224, 224))

    # 将图片转换为数组并预处理
    img1_array = image.img_to_array(img1)
    img2_array = image.img_to_array(img2)
    img1_array = np.expand_dims(img1_array, axis=0)
    img2_array = np.expand_dims(img2_array, axis=0)
    img1_array = preprocess_input(img1_array)
    img2_array = preprocess_input(img2_array)

    # 提取图片的特征
    features1 = model.predict(img1_array)
    features2 = model.predict(img2_array)

    # 扁平化特征
    features1_flat = features1.flatten()
    features2_flat = features2.flatten()

    # 计算余弦相似度
    cosine_similarity = np.dot(features1_flat, features2_flat) / (
                np.linalg.norm(features1_flat) * np.linalg.norm(features2_flat))
    return cosine_similarity

# 计算RGB平均值并返回颜色差异惩罚因子
def calculate_color_penalty(image1_path, image2_path):
    # 读取图像
    image1 = cv2.imread(image1_path)
    image2 = cv2.imread(image2_path)

    # 确保图像被成功读取
    if image1 is None or image2 is None:
        print("无法读取图像")
        return 1  # 默认惩罚因子为1（即不惩罚）

    # OpenCV 默认读取图像时是 BGR 格式，因此需要注意顺序
    blue1, green1, red1 = cv2.split(image1)
    blue2, green2, red2 = cv2.split(image2)

    # 计算每个通道的平均值
    red_avg1, green_avg1, blue_avg1 = np.mean(red1), np.mean(green1), np.mean(blue1)
    red_avg2, green_avg2, blue_avg2 = np.mean(red2), np.mean(green2), np.mean(blue2)

    # 计算RGB通道的差异（可以调节权重）
    color_diff = np.sqrt((red_avg1 - red_avg2)**2 + (green_avg1 - green_avg2)**2 + (blue_avg1 - blue_avg2)**2)

    # 设置颜色差异阈值，若差异较大，则减少相似度
    color_threshold = 30  # 颜色差异阈值（可以调节）
    penalty_factor = 1 - min(color_diff / color_threshold, 1)  # 惩罚因子，最大为1（不减小相似度）

    return penalty_factor

# 计算最终的相似度
def calculate_similarity(image1_path, image2_path):
    # 获取深度学习相似度
    deep_similarity = calculate_deep_similarity(image1_path, image2_path)

    # 计算颜色差异惩罚因子
    color_penalty = calculate_color_penalty(image1_path, image2_path)

    # 综合相似度，考虑颜色一致性
    final_similarity = deep_similarity * color_penalty
    return final_similarity

# 测试函数
# similarity = calculate_similarity('E:\_03_MyGame\git\price-comparator\img\search-target\\196395351688.jpg', 'E:\_03_MyGame\git\price-comparator\\4.webp')
# print(f'最终相似度：{similarity}')
