import tensorflow as tf
import numpy as np
from tensorflow.keras.applications import VGG16
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.vgg16 import preprocess_input
import cv2
from skimage.metrics import structural_similarity as ssim
import cv2
import numpy as np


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


def calculate_deep_similarity_crown(image1_path):
    # 读取图像
    image = cv2.imread(image1_path)

    # 确保图像被成功读取
    if image is None:
        print("无法读取图像")
    else:
        # 计算 RGB 平均值
        # OpenCV 默认读取图像时是 BGR 格式，因此需要注意顺序
        (blue, green, red) = cv2.split(image)

        # 计算每个通道的平均值
        blue_avg = np.mean(blue)
        green_avg = np.mean(green)
        red_avg = np.mean(red)

        # print(f"Red 平均值: {red_avg}")
        # print(f"Green 平均值: {green_avg}")
        # print(f"Blue 平均值: {blue_avg}")
        return int(red_avg)

# similarity = calculate_deep_similarity('E:\_03_MyGame\git\price-comparator\img\search-target\\196395351688.jpg', 'E:\_03_MyGame\git\price-comparator\img\goods_type\img.jpg')
# print(f'基于深度学习的相似度：{similarity}')