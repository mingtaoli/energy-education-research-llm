"""
能源教育与研究大模型包安装脚本。

这个包提供处理能源教育和研究文档的工具，
以为特定领域的大语言模型准备训练数据。
"""

from setuptools import setup, find_packages
import os

# 读取README文件内容
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

# 读取requirements文件内容（如果存在）
requirements_path = os.path.join(this_directory, 'requirements.txt')
install_requires = []
if os.path.exists(requirements_path):
    with open(requirements_path, 'r', encoding='utf-8') as f:
        install_requires = [line.strip() for line in f if line.strip() and not line.startswith('#')]
else:
    # 默认依赖
    install_requires = [
        'sentence-transformers>=2.0.0',
        'tqdm>=4.64.0',
        'numpy>=1.21.0',
        'torch>=1.9.0',
        'magic-pdf>=0.5.0',
        'pymupdf>=1.21.0',
        'python-docx>=0.8.11',
        'python-pptx>=0.6.21',
    ]

# 处理Windows特定依赖
import platform
if platform.system() == 'Windows':
    install_requires.append('comtypes>=1.1.10')

setup(
    name='energy-education-research-llm',
    version='0.1.0',
    author='AI4Energy 团队',
    author_email='contact@ai4energy.org',
    description='AI4Energy - 能源教育与研究大模型数据处理流水线',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/Ai4Energy/energy-education-research-llm',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
    python_requires='>=3.8',
    install_requires=install_requires,
    extras_require={
        'dev': [
            'pytest>=6.0',
            'black>=22.0.0',
            'flake8>=4.0.0',
        ],
        'all': [
            'comtypes>=1.1.10; platform_system=="Windows"',
            'sentence-transformers>=2.0.0',
            'tqdm>=4.64.0',
            'numpy>=1.21.0',
            'torch>=1.9.0',
            'magic-pdf>=0.5.0',
            'pymupdf>=1.21.0',
        ]
    },
    entry_points={
        'console_scripts': [
            'energy-llm-process=energy_education_research_llm.cli:main',
        ],
    },
    keywords=[
        'ai4energy',
        'energy',
        'education',
        'research',
        'llm',
        'datascience',
        'processing'
    ],
    license='MIT',
    project_urls={
        'Homepage': 'https://github.com/Ai4Energy/energy-education-research-llm',
        'Repository': 'https://github.com/Ai4Energy/energy-education-research-llm.git',
        'Issues': 'https://github.com/Ai4Energy/energy-education-research-llm/issues',
    },
)