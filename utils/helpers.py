"""
能源教育与研究大模型包的实用工具函数。
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


def ensure_directory_exists(path: str) -> Path:
    """
    确保目录存在，如有必要则创建。

    Args:
        path: 目录路径

    Returns:
        目录的Path对象
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def find_files(directory: str, extensions: List[str]) -> List[Path]:
    """
    在目录中查找具有给定扩展名的所有文件。

    Args:
        directory: 要搜索的目录
        extensions: 要查找的文件扩展名列表（例如 ['.txt', '.md']）

    Returns:
        匹配扩展名的文件路径列表
    """
    directory_path = Path(directory)
    found_files = []

    for ext in extensions:
        # 确保扩展名以点开头
        if not ext.startswith('.'):
            ext = '.' + ext

        found_files.extend(directory_path.rglob(f'*{ext}'))

    return sorted(found_files)


def get_file_stats(file_path: str) -> Dict[str, Any]:
    """
    获取文件统计信息。

    Args:
        file_path: 文件路径

    Returns:
        包含文件统计信息的字典
    """
    path = Path(file_path)
    stat = path.stat()

    return {
        'size': stat.st_size,
        'modified': stat.st_mtime,
        'created': stat.st_ctime,
        'name': path.name,
        'extension': path.suffix,
        'parent': str(path.parent)
    }


def validate_email(email: str) -> bool:
    """
    基本邮箱验证。

    Args:
        email: 要验证的邮箱地址

    Returns:
        有效返回True，否则返回False
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def clean_filename(filename: str, replacement: str = '_') -> str:
    """
    通过替换无效字符来清理文件名。

    Args:
        filename: 原始文件名
        replacement: 用来替换无效字符的字符

    Returns:
        清理后的文件名
    """
    # 各种系统中文件名不允许的字符
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, replacement)

    return filename.strip()


def split_text_by_sentences(text: str, min_length: int = 10) -> List[str]:
    """
    将文本按句子分割，只保留超过最小长度的句子。

    Args:
        text: 输入文本
        min_length: 要保留的句子最小长度

    Returns:
        超过最小长度的句子列表
    """
    # 按句子结尾（句号、感叹号、问号等）分割
    sentences = re.split(r'[.!?]+', text)

    # 按最小长度过滤并删除额外的空白
    return [s.strip() for s in sentences if len(s.strip()) > min_length]


def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """
    递归合并两个字典。

    Args:
        dict1: 第一个字典
        dict2: 要合并到第一个的第二个字典

    Returns:
        合并后的字典
    """
    result = dict1.copy()
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    return result