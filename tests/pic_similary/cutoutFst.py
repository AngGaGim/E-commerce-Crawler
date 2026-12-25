import cv2
import numpy as np


def grabcut_segmentation(image_path, output_path):
    """
    使用GrabCut算法进行抠图，背景设置为白色
    :param image_path: 输入图片路径
    :param output_path: 输出抠图结果路径
    """
    # 读取图片
    img = cv2.imread(image_path)
    if img is None:
        print("错误：无法读取图片，请检查路径是否正确！")
        return

    # 初始化GrabCut的掩码
    mask = np.zeros(img.shape[:2], np.uint8)  # 掩码矩阵
    bgd_model = np.zeros((1, 65), np.float64)  # 背景模型
    fgd_model = np.zeros((1, 65), np.float64)  # 前景模型

    # 定义ROI（Region of Interest，感兴趣区域）
    height, width = img.shape[:2]
    rect = (int(width * 0.25), int(height * 0.25), int(width * 0.75), int(height * 0.75))  # (x1, y1, x2, y2)

    # 执行GrabCut
    cv2.grabCut(img, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)

    # 创建掩码（0-背景，1-前景，2-可能是背景，3-可能是前景）
    mask_filter = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')

    # 创建一个白色背景
    white_background = np.ones_like(img, dtype=np.uint8) * 255

    # 将前景部分从原图复制到白色背景上
    result = np.where(mask_filter[:, :, np.newaxis] == 1, img, white_background)

    # 保存结果
    cv2.imwrite(output_path, result)
    print(f"抠图结果已保存至：{output_path}")


# 示例路径
image_path = "E:\\_03_MyGame\\git\\price-comparator\\tests\\pic_similary\\test\\Snipaste_2025-02-10_11-45-10.jpg"  # 替换为你的图片路径
output_path = "bag_cutout_white_bg10.png"  # 输出路径

# 执行抠图
grabcut_segmentation(image_path, output_path)