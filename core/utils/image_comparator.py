import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim
from PIL import Image
import requests
from io import BytesIO

class ImageComparator:

    @staticmethod
    def download_image(url):
        """
        从 URL 下载图片并转换为 OpenCV 格式。
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url,headers=headers)
        if response.status_code == 200:
            image = Image.open(BytesIO(response.content))
            return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR), image.format
        else:
            raise ValueError(f"无法下载图片，状态码: {response.status_code}")

    @staticmethod
    def resize_image(image, width=None, height=None):
        """
        调整图片大小。
        """
        if width is None and height is None:
            return image
        h, w = image.shape[:2]
        if width is None:
            ratio = height / h
            width = int(w * ratio)
        elif height is None:
            ratio = width / w
            height = int(h * ratio)
        return cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)
    @staticmethod
    def get_image_format(url):
        """
        判断图片格式（通过 URL 文件扩展名或文件头信息）。
        :param url: 图片 URL
        :return: 图片格式（如 "png" 或 "webp" 或 "jpg" 或 "jpeg"）
        """
        # 通过 URL 文件扩展名判断
        if url.lower().endswith(".png"):
            return "png"
        elif url.lower().endswith(".webp"):
            return "webp"
        elif url.lower().endswith(".jpg") or url.lower().endswith(".jpeg"):
            return "jpg"
        else:
            # 通过文件头信息判断
            try:
                response = requests.get(url, stream=True)
                if response.status_code == 200:
                    # 读取文件头信息
                    header = response.content[:12]
                    if header.startswith(b"\x89PNG\r\n\x1a\n"):
                        return "png"
                    elif header.startswith(b"RIFF") and header[8:12] == b"WEBP":
                        return "webp"
                    elif header.startswith(b"\xFF\xD8\xFF"):
                        return "jpg"
                    else:
                        return "unknown"
                else:
                    raise ValueError(f"无法下载图片，状态码: {response.status_code}")
            except Exception as e:
                print(f"获取图片格式时出错: {e}")
                return "unknown"

    @staticmethod
    def calculate_img_sim(origin_main_img_url, target_img_url):
        """
        计算两张图片的相似度（使用 SSIM 算法）。
        :param origin_main_img_url: 原始图片 URL
        :param target_img_url: 目标图片 URL
        :return: 相似度分数（0 到 1 之间，1 表示完全相同）
        """
        try:
            # 判断目标图片格式
            target_format = ImageComparator.get_image_format(target_img_url)
            print(f"目标图片格式: {target_format}")

            # 下载图片
            img1, _ = ImageComparator.download_image(origin_main_img_url)
            img2, _ = ImageComparator.download_image(target_img_url)

            # 调整图片大小，使其一致
            img1 = ImageComparator.resize_image(img1, width=500)
            img2 = ImageComparator.resize_image(img2, width=500)

            # 确保两张图片的尺寸完全一致
            if img1.shape != img2.shape:
                height = min(img1.shape[0], img2.shape[0])
                width = min(img1.shape[1], img2.shape[1])
                img1 = cv2.resize(img1, (width, height))
                img2 = cv2.resize(img2, (width, height))

            # 转换为灰度图
            img1_gray = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
            img2_gray = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

            # 计算 SSIM
            score, _ = ssim(img1_gray, img2_gray, full=True)
            return score

        except Exception as e:
            print(f"计算图片相似度时出错: {e}")
            return None


# 示例调用
if __name__ == "__main__":
    origin_main_img_url = "https://cncos.clim.cn/oldoperation/prod/images/b59b67ea3dc34323b002e6ddac554af6.jpg?imageMogr2/thumbnail/800x800"
    target_img_url = "https://gw.alicdn.com/bao/uploaded/i4/199571553/O1CN01pJk7Ed1NLK5zqJAKQ_!!199571553.png_.webp"
    import time
    start_time = time.time()
    similarity_score = ImageComparator.calculate_img_sim(origin_main_img_url, target_img_url)
    if similarity_score is not None:
        print(f"图片相似度: {similarity_score:.4f}")

    end_time =time.time()
    print(end_time-start_time)