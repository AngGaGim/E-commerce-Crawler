import cv2
import numpy as np
from tensorflow.python.ops.image_ops_impl import ssim


class CutoutFst:
    def __init__(self):
        pass

    def grabcut_segmentation(self, image_path, output_path):
        """
        使用 GrabCut 算法进行抠图，背景设置为白色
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

class CutoutSnd:
    def __init__(self):
        pass

    def grabcut_segmentation(self, image_path, output_path, rect=None, iter_count=5):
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

class JudgeColor:
    def __init__(self, color):
        pass

    def resize_image(self, image, target_size=(224, 224)):
        """
        调整图片大小
        :param image: 输入图片
        :param target_size: 目标大小 (width, height)
        :return: 调整大小后的图片
        """
        return cv2.resize(image, target_size, interpolation=cv2.INTER_AREA)

    def locate_bag(self, image):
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

    def extract_bag_region(self, image_path, target_size=(224, 224)):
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
        bag_box = self.locate_bag(img)
        if bag_box is None:
            raise ValueError("未找到包的位置！")

        # 提取包的区域
        x, y, w, h = bag_box
        bag_region = img[y:y + h, x:x + w]

        # 调整包的区域大小
        bag_region = self.resize_image(bag_region, target_size)
        return bag_region

    def extract_color_histogram(self, image, bins=32):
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

    def compare_color_histograms(self, hist1, hist2, threshold=0.9):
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

    def compare_bag_colors(self, image_path1, image_path2, threshold=0.9):
        """
        比较两张图片中包的颜色是否相同
        :param image_path1: 第一张图片路径
        :param image_path2: 第二张图片路径
        :param threshold: 相似度阈值
        :return: 是否相同（True/False），相似度分数
        """
        # 提取包的区域
        bag1 = self.extract_bag_region(image_path1)
        bag2 = self.extract_bag_region(image_path2)

        # 提取颜色直方图
        hist1 = self.extract_color_histogram(bag1)
        hist2 = self.extract_color_histogram(bag2)

        # 比较直方图
        is_similar, similarity = self.compare_color_histograms(hist1, hist2, threshold)
        return is_similar, similarity

class image_sim:
    def calculate_histogram(self, image):
        """
        计算图像的颜色直方图
        :param image: 输入的图像
        :return: 归一化后的颜色直方图
        """
        hist = cv2.calcHist([image], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        return hist

    def compare_histograms(self, histA, histB):
        """
        比较两个颜色直方图的相似度
        :param histA: 第一个图像的颜色直方图
        :param histB: 第二个图像的颜色直方图
        :return: 直方图相似度得分
        """
        # 使用 Bhattacharyya 距离来比较直方图，值越接近 0 越相似
        return cv2.compareHist(histA, histB, cv2.HISTCMP_BHATTACHARYYA)

    def compare_images(self, imageA, imageB):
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
        histA = self.calculate_histogram(resizedA)
        histB = self.calculate_histogram(resizedB)

        # 比较颜色直方图
        hist_score = self.compare_histograms(histA, histB)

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

if __name__ == '__main__':
    pass