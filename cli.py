"""
能源教育与研究大模型流水线命令行接口
"""

import argparse
import sys
from pathlib import Path

from energy_education_research_llm.data_processing.document_converter import DocumentConverter
from energy_education_research_llm.data_processing.pdf_extractor import PDFExtractor, MultiGPUPDFExtractor
from energy_education_research_llm.data_processing.text_cleaner import TextCleaner
from energy_education_research_llm.data_processing.deduplicator import SemanticDeduplicator


def main():
    parser = argparse.ArgumentParser(description='AI4Energy - 能源教育与研究大模型数据处理流水线')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # 文档转换命令
    convert_parser = subparsers.add_parser('convert-docs', help='将文档转换为PDF')
    convert_parser.add_argument('--input-dir', required=True, help='包含文档的输入目录')
    convert_parser.add_argument('--output-dir', required=True, help='PDF文件的输出目录')

    # PDF提取命令
    extract_parser = subparsers.add_parser('extract-pdf', help='从PDF文件中提取内容')
    extract_parser.add_argument('--input-dir', required=True, help='包含PDF文件的输入目录')
    extract_parser.add_argument('--output-dir', required=True, help='提取内容的输出目录')
    extract_parser.add_argument('--multi-gpu', action='store_true', help='使用多GPU处理')
    extract_parser.add_argument('--gpu-count', type=int, default=1, help='使用的GPU数量')

    # 文本清洗命令
    clean_parser = subparsers.add_parser('clean-text', help='清洗提取的文本内容')
    clean_parser.add_argument('--input-dir', required=True, help='包含markdown文件的输入目录')
    clean_parser.add_argument('--output-dir', required=True, help='清洗文本文件的输出目录')

    # 去重命令
    dedupe_parser = subparsers.add_parser('dedupe', help='对文本内容去重')
    dedupe_parser.add_argument('--input-file', required=True, help='要去重的输入文本文件')
    dedupe_parser.add_argument('--output-file', required=True, help='去重后内容的输出文件')
    dedupe_parser.add_argument('--threshold', type=float, default=0.8, help='去重的相似度阈值')

    args = parser.parse_args()

    if args.command == 'convert-docs':
        converter = DocumentConverter()
        converter.batch_convert(args.input_dir, args.output_dir)
        print(f"文档已从 {args.input_dir} 转换到 {args.output_dir}")

    elif args.command == 'extract-pdf':
        if args.multi_gpu:
            extractor = MultiGPUPDFExtractor(num_gpus=args.gpu_count)
        else:
            extractor = PDFExtractor()
        extractor.process_folder(args.input_dir, args.output_dir)
        print(f"PDF内容已从 {args.input_dir} 提取到 {args.output_dir}")

    elif args.command == 'clean-text':
        cleaner = TextCleaner()
        cleaner.process_markdown_files(args.input_dir, args.output_dir)
        print(f"文本已从 {args.input_dir} 清洗到 {args.output_dir}")

    elif args.command == 'dedupe':
        deduper = SemanticDeduplicator(similarity_threshold=args.threshold)
        deduper.deduplicate(args.input_file, args.output_file)
        print(f"文本已从 {args.input_file} 去重到 {args.output_file}")

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()