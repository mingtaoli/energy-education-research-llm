"""
Text Cleaner Module

This module handles the cleaning of extracted Markdown content,
removing noise and irrelevant information while preserving core academic content.
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class TextCleaner:
    """Clean extracted Markdown content to pure text."""

    def __init__(self):
        pass

    def clean_markdown(self, content: List[str]) -> List[str]:
        """
        Clean Markdown content by removing noise and irrelevant parts.

        Args:
            content: List of lines from Markdown file

        Returns:
            Cleaned list of lines
        """
        cleaned_content = []
        is_in_toc = False  # Flag to track if we're in table of contents
        previous_line = None

        for line in content:
            # Remove trailing spaces
            line = line.rstrip()

            # Skip table of contents sections
            if line.lower().startswith("contents") or "目录" in line or "目录" in line:
                is_in_toc = True
                continue
            if is_in_toc and (not line.strip() or line.startswith("#")):
                is_in_toc = False
            if is_in_toc:
                continue

            # Skip images and links
            if "![" in line or "](" in line:
                continue

            # Skip metadata like copyright, email, URLs
            if any(pattern in line.lower() for pattern in ["copyright", "email", "www.", "http", "@"]):
                continue

            # Remove bracketed content (likely references)
            line = re.sub(r"\[.*?\]", "", line)

            # Remove citation patterns like "Author(Year)" or "Author（Year）"
            line = re.sub(r"\b[A-Za-z\u4e00-\u9fa5]+(?:和[A-Za-z\u4e00-\u9fa5]+)?\s*[（(]\d{4}(?:，\d{4})*[）)]", "", line)

            # Remove excess blank lines (keep only one between paragraphs)
            if not line.strip():
                if previous_line is None or not previous_line.strip():
                    continue  # Skip if current and previous lines are both blank
                else:
                    cleaned_content.append("")  # Keep one blank line
            else:
                cleaned_content.append(line)  # Add non-blank line

            previous_line = line

        return cleaned_content

    def clean_and_extract_markdown(self, content: List[str]) -> List[str]:
        """
        Extract headings and their content from Markdown, then clean both.

        Args:
            content: List of lines from Markdown file

        Returns:
            List of cleaned content with headings
        """
        cleaned_content = self.clean_markdown(content)  # First do basic cleaning
        result = []
        current_title = None
        current_text = []
        skip_section = False  # Flag to skip sections

        for line in cleaned_content:
            # Check if this is a heading (starts with #)
            if line.startswith("#"):
                # Process the previous section if exists
                if current_title and current_text:
                    combined_text = "".join(current_text).strip()
                    # Check if content length exceeds 20 tokens
                    token_count = len(re.findall(r"[\u4e00-\u9fa5\w]+", combined_text))
                    if not skip_section and token_count > 20:
                        result.append(f"{current_title}\n{combined_text}\n")

                # Set up for new section
                current_title = line.strip()
                current_text = []
                # Check if we should skip this section
                skip_keywords = ["前言", "思考题", "参考文献", "致谢", "附录"]
                skip_section = any(keyword in current_title for keyword in skip_keywords)
            else:
                # Accumulate text under current heading
                if not skip_section and line.strip():  # Ignore blank lines
                    current_text.append(line.strip())

        # Process the last section
        if current_title and current_text:
            combined_text = "".join(current_text).strip()
            token_count = len(re.findall(r"[\u4e00-\u9fa5\w]+", combined_text))
            if not skip_section and token_count > 20:
                result.append(f"{current_title}\n{combined_text}\n")

        return result

    def process_markdown_files(self, input_folder: str, output_folder: str) -> Dict[str, Any]:
        """
        Process all Markdown files in a folder and save as text files.

        Args:
            input_folder: Input folder containing Markdown files
            output_folder: Output folder for cleaned text files

        Returns:
            Dictionary with processing statistics
        """
        input_path = Path(input_folder)
        output_path = Path(output_folder)

        # Create output directory
        output_path.mkdir(parents=True, exist_ok=True)

        results = {
            "processed": [],
            "skipped": [],
            "total": 0
        }

        for md_file in input_path.glob("*.md"):
            results["total"] += 1

            with open(md_file, 'r', encoding='utf-8') as file:
                content = file.readlines()

            # Clean and extract content
            cleaned_content = self.clean_and_extract_markdown(content)

            # Save to output file if not empty
            if cleaned_content:
                output_file = output_path / f"{md_file.stem}.txt"
                with open(output_file, 'w', encoding='utf-8') as cleaned_file:
                    cleaned_file.write("\n".join(cleaned_content))

                results["processed"].append(str(output_file))
                logger.info(f"Processed and saved: {output_file}")
            else:
                results["skipped"].append(str(md_file))
                logger.info(f"Skipped empty result for: {md_file}")

        logger.info(f"Text cleaning complete: {len(results['processed'])} processed, {len(results['skipped'])} skipped")
        return results