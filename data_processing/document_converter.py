"""
Document Converter Module

This module handles the conversion of various document formats
(Word, PowerPoint) to PDF format and extracts text content using pure Python libraries.
"""

import os
from pathlib import Path
from typing import Optional
import logging

try:
    from comtypes.client import CreateObject
    HAS_COMTYPES = True
except ImportError:
    HAS_COMTYPES = False
    logging.warning("comtypes not available. Document conversion will not work on Windows.")

try:
    from docx import Document
    from pptx import Presentation
    HAS_DOCX_PPTX = True
except ImportError:
    HAS_DOCX_PPTX = False
    logging.warning("python-docx or python-pptx not available. Direct text extraction will not work.")

logger = logging.getLogger(__name__)


class DocumentConverter:
    """Convert various document formats to PDF and extract text content."""

    def __init__(self):
        pass

    def has_compatibility(self):
        """Check if the system supports COM-based PDF conversion."""
        return HAS_COMTYPES

    def has_docx_pptx_support(self):
        """Check if the system supports direct text extraction."""
        return HAS_DOCX_PPTX

    def convert_to_pdf(self, input_path: str, output_path: str, file_type: str) -> bool:
        """
        Convert a single document to PDF using COM objects (Windows only).

        Args:
            input_path: Path to input document
            output_path: Path for output PDF
            file_type: File extension (e.g., '.docx', '.doc')

        Returns:
            True if conversion successful, False otherwise
        """
        if not HAS_COMTYPES:
            logger.error("comtypes not available. Cannot convert documents to PDF on this platform.")
            return False

        try:
            if file_type in ['.docx', '.doc']:
                word = CreateObject('Word.Application')
                doc = word.Documents.Open(input_path)
                doc.SaveAs(output_path, FileFormat=17)  # PDF format
                doc.Close()
                word.Quit()

            elif file_type in ['.pptx', '.ppt']:
                powerpoint = CreateObject('PowerPoint.Application')
                presentation = powerpoint.Presentations.Open(input_path)
                presentation.SaveAs(output_path, 32)  # PDF format
                presentation.Close()
                powerpoint.Quit()

            logger.info(f"Successfully converted: {input_path} -> {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error converting {input_path}: {e}")
            return False

    def extract_text_from_docx(self, file_path: str) -> str:
        """
        Extract text content from a Word document (.docx) using python-docx.

        Args:
            file_path: Path to the .docx file

        Returns:
            Extracted text content
        """
        if not HAS_DOCX_PPTX:
            raise ImportError("python-docx is required for text extraction. Please install it with: pip install python-docx")

        try:
            doc = Document(file_path)
            paragraphs = [paragraph.text for paragraph in doc.paragraphs]

            # Extract text from tables
            table_texts = []
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        table_texts.append(cell.text)

            # Extract text from text boxes
            textbox_texts = []
            for element in doc.element.body.iter():
                if element.tag.endswith('textbox'):
                    textbox_texts.append(element.text if element.text else "")

            # Combine paragraphs, table texts, and textbox texts
            all_text = paragraphs + table_texts + textbox_texts
            return '\n'.join([text for text in all_text if text.strip()])
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {e}")
            return ""

    def extract_text_from_pptx(self, file_path: str) -> str:
        """
        Extract text content from a PowerPoint presentation (.pptx) using python-pptx.

        Args:
            file_path: Path to the .pptx file

        Returns:
            Extracted text content
        """
        if not HAS_DOCX_PPTX:
            raise ImportError("python-pptx is required for text extraction. Please install it with: pip install python-pptx")

        try:
            prs = Presentation(file_path)
            text_list = []

            for slide_num, slide in enumerate(prs.slides):
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        text_list.append(f"[Slide {slide_num + 1}] {shape.text}")

                    # Handle tables in slides
                    if hasattr(shape, "has_table") and shape.has_table:
                        table = shape.table
                        for row in table.rows:
                            for cell in row.cells:
                                if cell.text:
                                    text_list.append(f"[Slide {slide_num + 1}, Table] {cell.text}")

                    # Handle text frames in shapes
                    if hasattr(shape, "text_frame") and shape.text_frame:
                        for paragraph in shape.text_frame.paragraphs:
                            text_list.append(f"[Slide {slide_num + 1}] {paragraph.text}")

            return '\n'.join([text for text in text_list if text.strip()])
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {e}")
            return ""

    def extract_text_from_document(self, file_path: str) -> str:
        """
        Extract text content from supported document formats.

        Args:
            file_path: Path to the document file

        Returns:
            Extracted text content
        """
        file_extension = Path(file_path).suffix.lower()

        if file_extension in ['.docx']:
            return self.extract_text_from_docx(file_path)
        elif file_extension in ['.pptx']:
            return self.extract_text_from_pptx(file_path)
        else:
            logger.warning(f"Unsupported file type for text extraction: {file_extension}")
            return ""

    def batch_extract_text(self, input_folder: str, output_folder: Optional[str] = None) -> int:
        """
        Batch extract text from all supported documents in a folder.

        Args:
            input_folder: Folder containing documents to extract text from
            output_folder: Output folder for text files. If None, uses input folder with txt extension.

        Returns:
            Number of successfully processed files
        """
        input_path = Path(input_folder)
        output_path = Path(output_folder) if output_folder else input_path.parent / f"{input_path.name}_extracted"

        # Create output directory if it doesn't exist
        output_path.mkdir(parents=True, exist_ok=True)

        supported_extensions = {'.docx', '.pptx'}
        processed_count = 0

        for file_path in input_path.rglob('*'):
            if file_path.suffix.lower() in supported_extensions:
                # Determine output path maintaining directory structure
                relative_path = file_path.relative_to(input_path)
                output_file = output_path / relative_path.with_suffix('.txt')

                # Create parent directories if needed
                output_file.parent.mkdir(parents=True, exist_ok=True)

                # Extract text
                text_content = self.extract_text_from_document(str(file_path))

                if text_content:
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(text_content)

                    logger.info(f"Text extracted from {file_path} to {output_file}")
                    processed_count += 1
                else:
                    logger.warning(f"No text extracted from {file_path}")

        logger.info(f"Batch text extraction completed. {processed_count} files processed.")
        return processed_count

    def batch_convert(self, input_folder: str, output_folder: Optional[str] = None) -> int:
        """
        Batch convert all supported documents in a folder to PDF.

        Args:
            input_folder: Folder containing documents to convert
            output_folder: Output folder for PDFs. If None, uses input folder.

        Returns:
            Number of successfully converted files
        """
        if not HAS_COMTYPES:
            logger.error("comtypes not available. Batch conversion to PDF requires Windows COM objects.")
            return 0

        input_path = Path(input_folder)
        output_path = Path(output_folder) if output_folder else input_path

        # Create output directory if it doesn't exist
        output_path.mkdir(parents=True, exist_ok=True)

        supported_extensions = {'.docx', '.doc', '.pptx', '.ppt'}
        converted_count = 0

        for file_path in input_path.rglob('*'):
            if file_path.suffix.lower() in supported_extensions:
                # Determine output path maintaining directory structure
                relative_path = file_path.relative_to(input_path)
                output_file = output_path / relative_path.with_suffix('.pdf')

                # Create parent directories if needed
                output_file.parent.mkdir(parents=True, exist_ok=True)

                success = self.convert_to_pdf(str(file_path), str(output_file), file_path.suffix.lower())
                if success:
                    converted_count += 1

        logger.info(f"Batch conversion completed. {converted_count} files converted.")
        return converted_count