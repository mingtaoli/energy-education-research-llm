# AI4Energy - 能源教育与研究大模型包文档

## 概述

这个包提供了一套完整的能源教育和研究文档数据处理流水线，用于为特定领域的大语言模型准备训练数据。包被组织成几个模块，处理数据预处理流水线的不同方面。

## 安装

### 从 PyPI 安装

```bash
pip install energy-education-research-llm
```

### 从源码安装

```bash
git clone https://github.com/Ai4Energy/energy-education-research-llm.git
cd energy-education-research-llm
pip install .
```

### 开发模式安装

```bash
pip install -e ".[dev]"
```

## 包结构

```
energy_education_research_llm/
├── data_processing/           # 核心数据处理模块
│   ├── document_converter.py # 将各种文档转换为PDF
│   ├── pdf_extractor.py      # 从PDF中提取内容
│   ├── text_cleaner.py       # 清洗提取的文本
│   └── deduplicator.py       # 去除语义重复
├── utils/                    # 实用工具函数
│   └── helpers.py
├── cli.py                    # 命令行接口
├── __init__.py               # 包初始化
└── setup.py                  # 安装脚本
```

## 核心模块

### DocumentConverter

将各种文档格式（Word、PowerPoint）转换为PDF格式。

```python
from energy_education_research_llm.data_processing.document_converter import DocumentConverter

converter = DocumentConverter()
converter.batch_convert("/path/to/documents", "/path/to/output/pdfs")
```

### PDFExtractor

使用MinerU技术从PDF文件中提取内容。

```python
from energy_education_research_llm.data_processing.pdf_extractor import PDFExtractor

extractor = PDFExtractor()
results = extractor.process_folder("/path/to/pdfs", "/path/to/output")
```

对于多GPU处理：

```python
from energy_education_research_llm.data_processing.pdf_extractor import MultiGPUPDFExtractor

extractor = MultiGPUPDFExtractor(num_gpus=4)
results = extractor.process_folder("/path/to/pdfs", "/path/to/output")
```

### TextCleaner

清洗提取的Markdown内容，去除噪音和无关信息。

```python
from energy_education_research_llm.data_processing.text_cleaner import TextCleaner

cleaner = TextCleaner()
results = cleaner.process_markdown_files("/path/to/markdown", "/path/to/cleaned")
```

### SemanticDeduplicator

使用Sentence-BERT模型移除语义相似的内容。

```python
from energy_education_research_llm.data_processing.deduplicator import SemanticDeduplicator

deduper = SemanticDeduplicator(similarity_threshold=0.8)
stats = deduper.deduplicate("/path/to/input.txt", "/path/to/output.txt")
```

## 命令行接口

该包提供了一个命令行接口以方便处理：

```bash
# 将文档转换为PDF
energy-llm-process convert-docs --input-dir /path/to/docs --output-dir /path/to/pdfs

# 从PDF中提取内容（单GPU）
energy-llm-process extract-pdf --input-dir /path/to/pdfs --output-dir /path/to/output

# 使用多GPU提取内容
energy-llm-process extract-pdf --input-dir /path/to/pdfs --output-dir /path/to/output --multi-gpu --gpu-count 4

# 清洗提取的文本
energy-llm-process clean-text --input-dir /path/to/markdown --output-dir /path/to/cleaned

# 内容去重
energy-llm-process dedupe --input-file /path/to/input.txt --output-file /path/to/output.txt --threshold 0.8
```

## 完整处理流水线示例

下面是一个通过整个流水线处理文档的完整示例：

```python
from energy_education_research_llm import (
    DocumentConverter,
    PDFExtractor,
    TextCleaner,
    SemanticDeduplicator
)

# 1. 将文档转换为PDF
converter = DocumentConverter()
converter.batch_convert("./raw_documents", "./pdfs")

# 2. 从PDF中提取内容
extractor = PDFExtractor()
extractor.process_folder("./pdfs", "./extracted")

# 3. 清洗提取的内容
cleaner = TextCleaner()
cleaner.process_markdown_files("./extracted/markdown", "./cleaned_text")

# 4. 执行语义去重
deduper = SemanticDeduplicator(similarity_threshold=0.8)

# 首先，合并所有清洗过的文件
import os
merged_file = "./cleaned_text/merged.txt"
with open(merged_file, "w", encoding="utf-8") as outfile:
    for file_name in os.listdir("./cleaned_text"):
        if file_name.endswith(".txt"):
            file_path = os.path.join("./cleaned_text", file_name)
            with open(file_path, "r", encoding="utf-8") as infile:
                outfile.write(infile.read() + "\n")

# 5. 对合并的内容进行去重
deduper.deduplicate("./cleaned_text/merged.txt", "./final_dataset.txt")
```

## 配置选项

每个模块接受各种配置选项：

### DocumentConverter
- 无需特定配置，使用Windows上的COM对象

### PDFExtractor
- 使用MinerU默认值，无需特定配置

### TextCleaner
- 无需特定配置，使用预定义的清洗规则

### SemanticDeduplicator
- `model_name`: 要使用的Sentence-BERT模型（默认: 'sentence-transformers/all-MiniLM-L6-v2'）
- `similarity_threshold`: 去重的相似度阈值（默认: 0.9）
- `batch_size`: 处理批次的大小（默认: 1024）
- `encoding`: 文本文件编码（默认: 'utf-8'）

## 错误处理

该包包含全面的错误处理：

- 文件存在性检查
- 每个模块中的适当异常处理
- 用于跟踪处理进度的日志
- 缺少可选依赖项时的优雅降级

## 依赖项

核心依赖：
- `sentence-transformers`
- `torch`
- `magic-pdf`
- `pymupdf`
- `tqdm`
- `numpy`

平台特定：
- `comtypes`（仅Windows，用于文档转换）

## 贡献

我们欢迎对项目的贡献！请查看GitHub上的贡献指南。

## 许可证

该项目根据MIT许可证授权 - 详见LICENSE文件。