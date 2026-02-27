# AI4Energy - 能源教育与研究大模型

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![PyPI version](https://badge.fury.io/py/energy-education-research-llm.svg)](https://badge.fury.io/py/energy-education-research-llm)

AI4Energy 是一个专注于能源领域教育科研的垂直大模型项目。本项目提供一套完整的数据处理管道，用于处理能源领域的学术文献、教科书和技术文档，为训练垂直领域的大语言模型做准备。

## 🚀 功能特性

- **多格式文档转换**：支持 Word、PPT 等格式转换为 PDF
- **PDF 内容提取**：使用 MinerU 高精度提取 PDF 内容为 Markdown
- **多 GPU 并行处理**：高效处理大规模文档集
- **智能文本清洗**：去除无关内容，保留核心学术内容
- **语义去重**：基于 Sentence-BERT 的语义去重功能
- **标准化输出**：支持多种输出格式（txt, jsonl）

## 📦 安装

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

## 🔧 依赖项

- Python >= 3.8
- torch >= 1.9.0
- magic-pdf >= 0.5.0
- sentence-transformers >= 2.0.0
- Windows: comtypes (用于文档转换)

## 🛠️ 使用方法

### 命令行使用

```bash
# PDF 文档转换（Windows）
energy-llm-process convert-docs --input-dir /path/to/docs --output-dir /path/to/pdfs

# PDF 内容提取
energy-llm-process extract-pdf --input-dir /path/to/pdfs --output-dir /path/to/markdown

# 文本清洗
energy-llm-process clean-text --input-dir /path/to/markdown --output-dir /path/to/cleaned

# 语义去重
energy-llm-process dedupe --input-file /path/to/text.txt --output-file /path/to/deduped.txt
```

### Python API 使用

```python
from energy_education_research_llm.data_processing.document_converter import DocumentConverter
from energy_education_research_llm.data_processing.pdf_extractor import PDFExtractor
from energy_education_research_llm.data_processing.text_cleaner import TextCleaner
from energy_education_research_llm.data_processing.deduplicator import SemanticDeduplicator

# 文档转换
converter = DocumentConverter()
converter.batch_convert("/path/to/input/folder", "/path/to/output/folder")

# PDF 提取
extractor = PDFExtractor()
extractor.process_folder("/path/to/pdf/folder", "/path/to/output/folder")

# 文本清洗
cleaner = TextCleaner()
cleaner.process_markdown_files("/path/to/markdown/folder", "/path/to/output/folder")

# 语义去重
deduper = SemanticDeduplicator()
deduper.deduplicate("/path/to/input.txt", "/path/to/output.txt")
```

## 🏗️ 项目结构

```
energy_education_research_llm/
├── data_processing/           # 数据处理模块
│   ├── __init__.py
│   ├── document_converter.py # 文档转换器
│   ├── pdf_extractor.py     # PDF提取器
│   ├── text_cleaner.py      # 文本清洗器
│   └── deduplicator.py      # 去重器
├── utils/                   # 工具函数
│   ├── __init__.py
│   └── helpers.py
├── cli.py                   # 命令行接口
└── __init__.py              # 包初始化
```

## 🧪 开发与测试

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/

# 代码格式化
black .
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来帮助改进这个项目！

## 📄 许可证

MIT License - 查看 [LICENSE](LICENSE) 文件获取详情。

## 🌟 致谢

- 感谢 OpenDataLab 的 MinerU 项目
- 感谢 Hugging Face 的 Transformers 生态

---

AI4Energy - 用AI推进能源教育