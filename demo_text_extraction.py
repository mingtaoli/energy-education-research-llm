"""
示例脚本：展示如何使用文档转换和文本提取功能
"""

import os
from pathlib import Path
from data_processing.document_converter import DocumentConverter

def demo_text_extraction():
    """演示如何从文档中提取文本"""
    converter = DocumentConverter()

    print("=== 文档文本提取功能演示 ===")

    # 检查库的兼容性
    try:
        from comtypes.client import CreateObject
        has_comtypes = True
    except ImportError:
        has_comtypes = False

    try:
        from docx import Document
        from pptx import Presentation
        has_docx_pptx = True
    except ImportError:
        has_docx_pptx = False

    print(f"PDF转换支持 (Windows COM): {'是' if has_comtypes else '否'}")
    print(f"直接文本提取支持: {'是' if has_docx_pptx else '否'}")

    if has_docx_pptx:
        print("\n使用方法:")
        print("1. 提取单个文档的文本:")
        print("   text = converter.extract_text_from_document('path/to/doc.docx')")
        print("   text = converter.extract_text_from_document('path/to/pres.pptx')")

        print("\n2. 批量提取文本:")
        print("   count = converter.batch_extract_text('input_folder', 'output_folder')")

        print("\n3. 提取特定格式:")
        print("   text = converter.extract_text_from_docx('path/to/doc.docx')")
        print("   text = converter.extract_text_from_pptx('path/to/pres.pptx')")

    if has_comtypes:
        print("\n4. 转换为PDF (仅Windows):")
        print("   success = converter.convert_to_pdf('input.docx', 'output.pdf', '.docx')")
        print("   count = converter.batch_convert('input_folder', 'output_folder')")


def create_example_usage():
    """创建示例用法"""
    print("\n=== 示例代码 ===")

    example_code = '''
# 导入库
from data_processing.document_converter import DocumentConverter

# 创建转换器实例
converter = DocumentConverter()

# 从Word文档提取文本
docx_text = converter.extract_text_from_document('report.docx')
print("DOCX文档内容:", docx_text[:200], "...")  # 只显示前200字符

# 从PowerPoint演示文稿提取文本
pptx_text = converter.extract_text_from_document('presentation.pptx')
print("PPTX文档内容:", pptx_text[:200], "...")  # 只显示前200字符

# 批量提取文本
extracted_count = converter.batch_extract_text('documents/', 'extracted_texts/')
print(f"成功提取了 {extracted_count} 个文档的文本")

# 如果在Windows上，也可以转换为PDF
# success = converter.convert_to_pdf('input.docx', 'output.pdf', '.docx')
'''
    print(example_code)


if __name__ == "__main__":
    demo_text_extraction()
    create_example_usage()