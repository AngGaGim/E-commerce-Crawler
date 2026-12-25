import os
from pathlib import Path
from typing import BinaryIO, Union
from flask import Flask


class Storage:
    def __init__(self):
        self.folder: Union[Path, None] = None

    def init_app(self, app: Flask) -> None:
        """初始化存储路径"""
        folder = app.config.get('STORAGE_LOCAL_PATH', 'storage')
        self.folder = Path(folder if os.path.isabs(folder) else os.path.join(app.root_path, folder))

    def get_full_path(self, path: str) -> Path:
        """获取完整文件路径"""
        if not self.folder:
            raise RuntimeError("Storage not initialized")
        return self.folder / path.lstrip('/')

    def file_exists(self, file_path: str) -> bool:
        """
        检查文件是否存在
        :param file_path: 相对文件路径
        :return: bool
        """
        try:
            return self.get_full_path(file_path).exists()
        except RuntimeError:
            return False

    def load(self, file_path: str) -> BinaryIO:
        """
        加载文件
        :param file_path: 相对文件路径
        :return: 文件对象
        :raises: FileNotFoundError, RuntimeError
        """
        full_path = self.get_full_path(file_path)
        if not full_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        return full_path.open('rb')


storage = Storage()


def init_app(app: Flask) -> None:
    storage.init_app(app)
