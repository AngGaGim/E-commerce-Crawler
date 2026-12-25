import cv2
from skimage.metrics import structural_similarity as ssim
import numpy as np

def calculate_histogram(image):
    """
    计算图像的颜色直方图
    :param image: 输入的图像
    :return: 归一化后的颜色直方图
    """
    hist = cv2.calcHist([image], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    hist = cv2.normalize(hist, hist).flatten()
    return hist

def compare_histograms(histA, histB):
    """
    比较两个颜色直方图的相似度
    :param histA: 第一个图像的颜色直方图
    :param histB: 第二个图像的颜色直方图
    :return: 直方图相似度得分
    """
    # 使用 Bhattacharyya 距离来比较直方图，值越接近 0 越相似
    return cv2.compareHist(histA, histB, cv2.HISTCMP_BHATTACHARYYA)

def compare_images(imageA, imageB):
    """
    综合比较两张图像的相似度
    :param imageA: 第一张图像
    :param imageB: 第二张图像
    :return: 综合相似度得分
    """
    # 调整图像大小为相同尺寸
    height = max(imageA.shape[0], imageB.shape[0])
    width = max(imageA.shape[1], imageB.shape[1])

    resizedA = cv2.resize(imageA, (width, height))
    resizedB = cv2.resize(imageB, (width, height))

    # 计算颜色直方图
    histA = calculate_histogram(resizedA)
    histB = calculate_histogram(resizedB)

    # 比较颜色直方图
    hist_score = compare_histograms(histA, histB)

    # 计算结构相似性指数（SSIM）
    grayA = cv2.cvtColor(resizedA, cv2.COLOR_BGR2GRAY)
    grayB = cv2.cvtColor(resizedB, cv2.COLOR_BGR2GRAY)
    ssim_score = ssim(grayA, grayB)

    # 结合颜色直方图和 SSIM 得分，颜色权重可以根据实际情况调整
    color_weight = 0.6
    ssim_weight = 0.4
    combined_score = (1 - hist_score) * color_weight + ssim_score * ssim_weight

    # 确保得分在 0 到 1 之间
    combined_score = max(0, min(1, combined_score))

    return combined_score

# 读取两张图片
image1 = cv2.imread('E:\\_03_MyGame\\git\\price-comparator\\bag_cutout_grabcut_white_bg5.png')
image2 = cv2.imread('E:\\_03_MyGame\\git\\price-comparator\\tests\\pic_similary\\test\\461ea6c5269d4caeac1e31e236617f42.jpg')

# 检查图片是否成功读取
if image1 is None or image2 is None:
    print("无法读取图片，请检查图片路径。")
else:
    # 计算相似度
    similarity_score = compare_images(image1, image2)

    print(f"两张图片的相似度为: {similarity_score:.2f}")