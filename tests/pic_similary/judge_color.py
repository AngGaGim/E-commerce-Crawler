import cv2
import numpy as np


def resize_image(image, target_size=(224, 224)):
    """
    调整图片大小
    :param image: 输入图片
    :param target_size: 目标大小 (width, height)
    :return: 调整大小后的图片
    """
    return cv2.resize(image, target_size, interpolation=cv2.INTER_AREA)


def locate_bag(image):
    """
    定位图片中包的位置（假设包是图片中最显著的对象）
    :param image: 输入图片
    :return: 包的边界框 (x, y, w, h)
    """
    # 转换为灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 使用边缘检测找到包的轮廓
    edges = cv2.Canny(gray, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 找到最大的轮廓（假设包是图片中最显著的对象）
    if contours:
        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)
        return x, y, w, h
    else:
        return None  # 如果没有找到轮廓，返回 None


def extract_bag_region(image_path, target_size=(224, 224)):
    """
    提取图片中包的区域
    :param image_path: 图片路径
    :param target_size: 目标大小
    :return: 包的区域图片
    """
    # 读取图片
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("无法读取图片，请检查路径是否正确！")

    # 定位包的位置
    bag_box = locate_bag(img)
    if bag_box is None:
        raise ValueError("未找到包的位置！")

    # 提取包的区域
    x, y, w, h = bag_box
    bag_region = img[y:y + h, x:x + w]

    # 调整包的区域大小
    bag_region = resize_image(bag_region, target_size)
    return bag_region


def extract_color_histogram(image, bins=32):
    """
    提取图片的颜色直方图（使用 LAB 颜色空间）
    :param image: 输入图片
    :param bins: 直方图的 bin 数量
    :return: 颜色直方图
    """
    # 转换为 LAB 颜色空间（对亮度变化更鲁棒）
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

    # 计算直方图（仅关注 A 和 B 通道，忽略亮度 L）
    hist_a = cv2.calcHist([lab], [1], None, [bins], [0, 256])
    hist_b = cv2.calcHist([lab], [2], None, [bins], [0, 256])
    hist = np.concatenate([hist_a, hist_b]).flatten()

    # 归一化直方图
    hist = cv2.normalize(hist, hist).flatten()
    return hist


def compare_color_histograms(hist1, hist2, threshold=0.9):
    """
    比较两个颜色直方图的相似度
    :param hist1: 第一个直方图
    :param hist2: 第二个直方图
    :param threshold: 相似度阈值（0 到 1 之间）
    :return: 是否相似（True/False），相似度分数
    """
    # 使用卡方距离比较直方图
    chi_square = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CHISQR)
    similarity = 1 / (1 + chi_square)  # 将距离转换为相似度（0~1）

    # 判断是否相似
    is_similar = similarity >= threshold
    return is_similar, similarity


def compare_bag_colors(image_path1, image_path2, threshold=0.9):
    """
    比较两张图片中包的颜色是否相同
    :param image_path1: 第一张图片路径
    :param image_path2: 第二张图片路径
    :param threshold: 相似度阈值
    :return: 是否相同（True/False），相似度分数
    """
    # 提取包的区域
    bag1 = extract_bag_region(image_path1)
    bag2 = extract_bag_region(image_path2)

    # 提取颜色直方图
    hist1 = extract_color_histogram(bag1)
    hist2 = extract_color_histogram(bag2)

    # 比较直方图
    is_similar, similarity = compare_color_histograms(hist1, hist2, threshold)
    return is_similar, similarity


# 示例调用
if __name__ == "__main__":
    image_path1 = "E:\\_03_MyGame\\git\\price-comparator\\tests\\pic_similary\\test\\461ea6c5269d4caeac1e31e236617f42.jpg"  # 替换为你的第一张图片路径
    image_path2 = "E:\\_03_MyGame\\git\price-comparator\\bag_cutout_white_bg11.png"  # 替换为你的第二张图片路径

    # 比较颜色
    is_similar, similarity = compare_bag_colors(image_path1, image_path2)

    if is_similar:
        print(f"两个包的颜色相同！相似度分数: {similarity:.4f}")
    else:
        print(f"两个包的颜色不同！相似度分数: {similarity:.4f}")