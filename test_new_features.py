"""
简单测试脚本，验证新增功能是否正常工作
"""
import sys
import os
from pathlib import Path

# 添加项目路径到sys.path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """测试必要的导入是否成功"""
    print("测试导入...")

    try:
        from data_processing.document_converter import DocumentConverter
        print("✓ DocumentConverter 导入成功")
    except ImportError as e:
        print(f"✗ DocumentConverter 导入失败: {e}")
        return False

    # 测试是否可以初始化（不引发错误）
    try:
        converter = DocumentConverter()
        print("✓ DocumentConverter 初始化成功")
    except Exception as e:
        print(f"✗ DocumentConverter 初始化失败: {e}")
        return False

    return True


def test_setup_py_updated():
    """测试setup.py是否已更新"""
    print("\n检查setup.py依赖...")

    with open('setup.py', 'r', encoding='utf-8') as f:
        content = f.read()

    if 'python-docx>=' in content and 'python-pptx>=' in content:
        print("✓ setup.py 已正确更新，包含python-docx和python-pptx依赖")
        return True
    else:
        print("✗ setup.py 中未找到预期的依赖")
        return False


def test_pyproject_toml_updated():
    """测试pyproject.toml是否已更新"""
    print("检查pyproject.toml依赖...")

    with open('pyproject.toml', 'r', encoding='utf-8') as f:
        content = f.read()

    if 'python-docx>=' in content and 'python-pptx>=' in content:
        print("✓ pyproject.toml 已正确更新，包含python-docx和python-pptx依赖")
        return True
    else:
        print("✗ pyproject.toml 中未找到预期的依赖")
        return False


def test_function_exists():
    """测试新函数是否存在"""
    print("\n检查新功能是否存在...")

    try:
        from data_processing.document_converter import DocumentConverter
        converter = DocumentConverter()

        # 检查新添加的方法是否存在
        methods_to_check = [
            'extract_text_from_docx',
            'extract_text_from_pptx',
            'extract_text_from_document',
            'batch_extract_text'
        ]

        all_found = True
        for method in methods_to_check:
            if hasattr(converter, method):
                print(f"✓ {method} 方法存在")
            else:
                print(f"✗ {method} 方法不存在")
                all_found = False

        return all_found
    except Exception as e:
        print(f"✗ 检查方法时出错: {e}")
        return False


def main():
    print("开始验证新增功能...")
    print("="*50)

    results = []
    results.append(test_imports())
    results.append(test_setup_py_updated())
    results.append(test_pyproject_toml_updated())
    results.append(test_function_exists())

    print("\n" + "="*50)
    print("验证总结:")

    if all(results):
        print("✓ 所有验证通过！新增功能已成功集成。")
        print("\n主要变更包括:")
        print("- 在setup.py和pyproject.toml中添加了python-docx和python-pptx依赖")
        print("- 在DocumentConverter类中添加了直接文本提取功能")
        print("- 支持从.docx和.pptx文件直接提取文本内容")
        print("- 提供了批量文本提取功能")
        print("- 保留了原有的PDF转换功能")
        return True
    else:
        print("✗ 部分验证失败，请检查上述错误。")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)