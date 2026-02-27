"""
Document Converter Module

This module handles the conversion of various document formats
(Word, PowerPoint) to PDF format using COM objects on Windows.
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

logger = logging.getLogger(__name__)


class DocumentConverter:
    """Convert various document formats to PDF."""

    def __init__(self):
        if not HAS_COMTYPES:
            raise ImportError(
                "comtypes is required for document conversion on Windows. "
                "Please install it with: pip install comtypes"
            )

    def convert_to_pdf(self, input_path: str, output_path: str, file_type: str) -> bool:
        """
        Convert a single document to PDF.

        Args:
            input_path: Path to input document
            output_path: Path for output PDF
            file_type: File extension (e.g., '.docx', '.pptx')

        Returns:
            True if conversion successful, False otherwise
        """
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

    def batch_convert(self, input_folder: str, output_folder: Optional[str] = None) -> int:
        """
        Batch convert all supported documents in a folder to PDF.

        Args:
            input_folder: Folder containing documents to convert
            output_folder: Output folder for PDFs. If None, uses input folder.

        Returns:
            Number of successfully converted files
        """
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