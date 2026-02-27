"""
能源教育与研究大模型包使用示例。
"""

from pathlib import Path
import tempfile
import os

from energy_education_research_llm import (
    DocumentConverter,
    PDFExtractor,
    TextCleaner,
    SemanticDeduplicator
)


def example_usage():
    """演示包的使用方法。"""
    print("AI4Energy - 能源教育与研究大模型包演示")
    print("=" * 60)

    # 示例：展示如何使用每个组件
    print("\n1. 文档转换:")
    print("   converter = DocumentConverter()")
    print("   converter.batch_convert('/path/to/docs', '/path/to/pdfs')")

    print("\n2. PDF提取:")
    print("   extractor = PDFExtractor()")
    print("   extractor.process_folder('/path/to/pdfs', '/path/to/output')")

    print("\n3. 文本清洗:")
    print("   cleaner = TextCleaner()")
    print("   cleaner.process_markdown_files('/path/to/md', '/path/to/cleaned')")

    print("\n4. 语义去重:")
    print("   deduper = SemanticDeduplicator(similarity_threshold=0.8)")
    print("   deduper.deduplicate('/path/to/input.txt', '/path/to/output.txt')")

    print("\n" + "=" * 60)
    print("有关详细用法，请参见 README.md 文件或访问:")
    print("https://github.com/Ai4Energy/energy-education-research-llm")


if __name__ == "__main__":
    example_usage()