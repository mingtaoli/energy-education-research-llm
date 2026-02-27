"""
AI4Energy - 能源教育与研究大模型数据处理流水线

这个包提供了一套完整的能源教育和研究文档数据处理流水线，
用于为特定领域的大语言模型准备训练数据。
"""

__version__ = "0.1.0"
__author__ = "AI4Energy 团队"
__license__ = "MIT"

# 导入主要模块
from .data_processing.document_converter import DocumentConverter
from .data_processing.pdf_extractor import PDFExtractor
from .data_processing.text_cleaner import TextCleaner
from .data_processing.deduplicator import SemanticDeduplicator

__all__ = [
    "DocumentConverter",
    "PDFExtractor",
    "TextCleaner",
    "SemanticDeduplicator"
]