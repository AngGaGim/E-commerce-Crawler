import cv2
import numpy as np


def grabcut_segmentation(image_path, output_path, rect=None, iter_count=5):
    """
    使用 GrabCut 算法进行抠图，背景设置为白色。
    :param image_path: 输入图片路径
    :param output_path: 输出抠图结果路径
    :param rect: 手动指定的 ROI 区域 (x, y, w, h)，如果为 None，则自动使用全图
    :param iter_count: GrabCut 迭代次数
    """
    # 读取图片
    img = cv2.imread(image_path)
    if img is None:
        print("错误：无法读取图片，请检查路径是否正确！")
        return

    # 初始化 GrabCut 的掩码
    mask = np.zeros(img.shape[:2], np.uint8)  # 掩码矩阵
    bgd_model = np.zeros((1, 65), np.float64)  # 背景模型
    fgd_model = np.zeros((1, 65), np.float64)  # 前景模型

    # 如果未指定 ROI，则使用全图
    if rect is None:
        rect = (50, 50, img.shape[1] - 100, img.shape[0] - 100)  # 默认 ROI

    # 执行 GrabCut
    cv2.grabCut(img, mask, rect, bgd_model, fgd_model, iter_count, cv2.GC_INIT_WITH_RECT)

    # 创建掩码（0-背景，1-前景，2-可能是背景，3-可能是前景）
    mask_filter = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')

    # 创建一个白色背景
    white_background = np.ones_like(img, dtype=np.uint8) * 255

    # 将前景部分从原图复制到白色背景上
    result = np.where(mask_filter[:, :, np.newaxis] == 1, img, white_background)

    # 保存结果
    cv2.imwrite(output_path, result)
    print(f"抠图结果已保存至：{output_path}")


# 示例调用
if __name__ == "__main__":
    image_path = "E:\\_03_MyGame\\git\\price-comparator\\bag_cutout_white_bg10.png"  # 替换为你的图片路径
    output_path = "bag_cutout_white_bg11.png"  # 输出路径
    grabcut_segmentation(image_path, output_path)