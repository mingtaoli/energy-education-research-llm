"""
PDF Extractor Module

This module handles the extraction of content from PDF files using MinerU,
converting PDFs to Markdown format with support for both single and multi-GPU processing.
"""

import os
import math
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging
from magic_pdf.data.data_reader_writer import FileBasedDataWriter, FileBasedDataReader
from magic_pdf.data.dataset import PymuDocDataset
from magic_pdf.model.doc_analyze_by_custom_model import doc_analyze
from magic_pdf.config.enums import SupportedPdfParseMethod

try:
    import torch
    import torch.multiprocessing as mp
    from multiprocessing import Pool
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False
    logging.warning("PyTorch not available. Multi-GPU processing will not work.")

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extract content from PDF files using MinerU."""

    def __init__(self):
        if not HAS_TORCH:
            logger.warning("PyTorch not available. Some features may not work properly.")

    def is_file_processed(self, pdf_file_name: str, output_dir: str) -> bool:
        """
        Check if a PDF file has already been processed.

        Args:
            pdf_file_name: Path to the PDF file
            output_dir: Output directory

        Returns:
            True if file is already processed, False otherwise
        """
        name_without_suff = Path(pdf_file_name).stem
        md_file_path = os.path.join(output_dir, "markdown", f"{name_without_suff}.md")
        content_list_path = os.path.join(output_dir, "markdown", f"{name_without_suff}_content_list.json")

        return os.path.exists(md_file_path) and os.path.exists(content_list_path)

    def process_pdf(self, pdf_file_name: str, output_dir: str = "output") -> bool:
        """
        Process a single PDF file.

        Args:
            pdf_file_name: Path to the PDF file
            output_dir: Output directory

        Returns:
            True if processing successful, False otherwise
        """
        try:
            # Check if file is already processed
            if self.is_file_processed(pdf_file_name, output_dir):
                logger.info(f"Skipping already processed file: {pdf_file_name}")
                return True

            name_without_suff = Path(pdf_file_name).stem

            local_image_dir = os.path.join(output_dir, "images", name_without_suff)
            local_md_dir = os.path.join(output_dir, "markdown")
            os.makedirs(local_image_dir, exist_ok=True)
            os.makedirs(local_md_dir, exist_ok=True)

            image_writer = FileBasedDataWriter(local_image_dir)
            md_writer = FileBasedDataWriter(local_md_dir)

            reader = FileBasedDataReader("")
            pdf_bytes = reader.read(pdf_file_name)
            ds = PymuDocDataset(pdf_bytes)

            # Determine parsing method
            parse_method = ds.classify()
            if parse_method == SupportedPdfParseMethod.OCR:
                infer_result = ds.apply(doc_analyze, ocr=True)
                pipe_result = infer_result.pipe_ocr_mode(image_writer)
            else:
                infer_result = ds.apply(doc_analyze, ocr=False)
                pipe_result = infer_result.pipe_txt_mode(image_writer)

            # Output result files
            pipe_result.dump_md(md_writer, f"{name_without_suff}.md", os.path.basename(local_image_dir))
            pipe_result.dump_content_list(md_writer, f"{name_without_suff}_content_list.json", os.path.basename(local_image_dir))

            logger.info(f"Successfully processed: {pdf_file_name}")
            return True

        except Exception as e:
            logger.error(f"Error processing {pdf_file_name}: {e}")
            return False

    def process_folder(self, input_folder: str, output_dir: str = "output") -> Dict[str, Any]:
        """
        Process all PDF files in a folder.

        Args:
            input_folder: Input folder containing PDF files
            output_dir: Output directory

        Returns:
            Dictionary with processing statistics
        """
        os.makedirs(output_dir, exist_ok=True)

        results = {
            "processed": [],
            "failed": [],
            "total": 0
        }

        for root, _, files in os.walk(input_folder):
            for file in files:
                if file.lower().endswith(".pdf"):
                    pdf_file_path = os.path.join(root, file)
                    results["total"] += 1

                    success = self.process_pdf(pdf_file_path, output_dir)
                    if success:
                        results["processed"].append(pdf_file_path)
                        logger.info(f"✓ Processed: {file}")
                    else:
                        results["failed"].append(pdf_file_path)
                        logger.error(f"✗ Failed: {file}")

        logger.info(f"Processing complete: {len(results['processed'])} processed, {len(results['failed'])} failed")
        return results


class MultiGPUPDFExtractor(PDFExtractor):
    """Multi-GPU PDF Extractor using multiprocessing."""

    def __init__(self, num_gpus: int = 1):
        super().__init__()
        self.num_gpus = num_gpus

    def process_chunk(self, pdf_files_chunk: List[str], output_dir: str, gpu_id: int) -> None:
        """
        Process a chunk of PDF files using a specific GPU.

        Args:
            pdf_files_chunk: List of PDF file paths to process
            output_dir: Output directory
            gpu_id: GPU ID to use for this process
        """
        # Set CUDA_VISIBLE_DEVICES for this process
        os.environ["CUDA_VISIBLE_DEVICES"] = str(gpu_id)

        # Re-import necessary modules after setting environment variable
        from magic_pdf.data.data_reader_writer import FileBasedDataWriter, FileBasedDataReader
        from magic_pdf.data.dataset import PymuDocDataset
        from magic_pdf.model.doc_analyze_by_custom_model import doc_analyze
        from magic_pdf.config.enums import SupportedPdfParseMethod

        logger.info(f"Process {os.getpid()} using GPU {gpu_id}")

        for pdf_file in pdf_files_chunk:
            self.process_pdf(pdf_file, output_dir)

        logger.info(f"Process {os.getpid()} done with GPU {gpu_id}")

    def process_folder(self, input_folder: str, output_dir: str = "output") -> Dict[str, Any]:
        """
        Process all PDF files in a folder using multiple GPUs.

        Args:
            input_folder: Input folder containing PDF files
            output_dir: Output directory

        Returns:
            Dictionary with processing statistics
        """
        os.makedirs(output_dir, exist_ok=True)

        # Gather all PDF files
        all_pdf_files = []
        for root, _, files in os.walk(input_folder):
            for file in files:
                if file.lower().endswith(".pdf"):
                    pdf_file_path = os.path.join(root, file)
                    all_pdf_files.append(pdf_file_path)

        total_files = len(all_pdf_files)
        if total_files == 0:
            logger.info("No PDF files found.")
            return {"processed": [], "failed": [], "total": 0}

        logger.info(f"Found {total_files} PDF files. Starting multi-GPU processing...")

        # Split files into chunks for each GPU
        chunk_size = math.ceil(total_files / self.num_gpus)
        pdf_file_chunks = [
            all_pdf_files[i:i + chunk_size]
            for i in range(0, total_files, chunk_size)
        ]

        # Initialize multiprocessing
        if not hasattr(mp, '_popen_fork'):
            # Use spawn method for compatibility
            mp.set_start_method('spawn', force=True)

        # Create process pool
        with Pool(processes=self.num_gpus) as pool:
            for gpu_id, chunk in enumerate(pdf_file_chunks):
                if chunk:  # Only submit if chunk is not empty
                    pool.apply_async(self.process_chunk, (chunk, output_dir, gpu_id))

            pool.close()
            pool.join()

        # Collect results
        results = {
            "processed": [],
            "failed": [],
            "total": total_files
        }

        # Since multiprocessing makes it hard to track individual successes/failures
        # in real-time, we'll check what was actually processed
        for root, _, files in os.walk(input_folder):
            for file in files:
                if file.lower().endswith(".pdf"):
                    pdf_file_path = os.path.join(root, file)
                    if self.is_file_processed(pdf_file_path, output_dir):
                        results["processed"].append(pdf_file_path)
                    else:
                        results["failed"].append(pdf_file_path)

        logger.info(f"Multi-GPU processing complete: {len(results['processed'])} processed, {len(results['failed'])} failed")
        return results