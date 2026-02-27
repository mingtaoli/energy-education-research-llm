"""
Semantic Deduplicator Module

This module handles semantic deduplication of text content using
Sentence-BERT models to identify and remove semantically similar content.
"""

import sys
import os
from pathlib import Path
from typing import List, Tuple, Optional
import logging
import numpy as np

try:
    from sentence_transformers import SentenceTransformer
    from tqdm import tqdm
    HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    HAS_SENTENCE_TRANSFORMERS = False
    logging.warning("sentence-transformers not available. Deduplication will not work.")

logger = logging.getLogger(__name__)


class SemanticDeduplicator:
    """Semantic deduplicator using Sentence-BERT models."""

    def __init__(self,
                 model_name: str = 'sentence-transformers/all-MiniLM-L6-v2',
                 similarity_threshold: float = 0.9,
                 batch_size: int = 1024,
                 encoding: str = 'utf-8'):
        """
        Initialize the deduplicator.

        Args:
            model_name: Name of the SentenceTransformer model to use
            similarity_threshold: Threshold for considering texts as similar (0-1)
            batch_size: Size of batches for processing
            encoding: Text file encoding
        """
        if not HAS_SENTENCE_TRANSFORMERS:
            raise ImportError(
                "sentence-transformers is required for semantic deduplication. "
                "Please install it with: pip install sentence-transformers"
            )

        self.model_name = model_name
        self.similarity_threshold = similarity_threshold
        self.batch_size = batch_size
        self.encoding = encoding
        self.model = SentenceTransformer(model_name)

    def deduplicate(self, input_file: str, output_file: str) -> Dict[str, int]:
        """
        Perform semantic deduplication on a text file.

        Args:
            input_file: Path to input text file
            output_file: Path to output deduplicated text file

        Returns:
            Dictionary with statistics about the deduplication process
        """
        # Initialize storage for embeddings and texts
        retained_embeddings = []
        retained_texts = []

        input_path = Path(input_file)
        output_path = Path(output_file)

        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(input_path, 'r', encoding=self.encoding) as fin, \
             open(output_path, 'w', encoding=self.encoding) as fout:

            buffer_lines = []
            line_count = 0
            unique_count = 0

            for line in tqdm(fin, desc="Processing"):
                text = line.strip()
                if not text:
                    continue
                buffer_lines.append(text)

                # Process in batches
                if len(buffer_lines) >= self.batch_size:
                    unique_lines = self._process_batch(buffer_lines, retained_embeddings, retained_texts)

                    # Write retained lines and update embeddings
                    for t, emb in unique_lines:
                        fout.write(t + "\n")
                        retained_embeddings.append(emb)
                        retained_texts.append(t)

                    unique_count += len(unique_lines)
                    line_count += len(buffer_lines)
                    buffer_lines = []

            # Process remaining lines
            if buffer_lines:
                unique_lines = self._process_batch(buffer_lines, retained_embeddings, retained_texts)
                for t, emb in unique_lines:
                    fout.write(t + "\n")
                    retained_embeddings.append(emb)
                    retained_texts.append(t)

                unique_count += len(unique_lines)
                line_count += len(buffer_lines)

        stats = {
            "input_lines": line_count,
            "output_lines": unique_count,
            "removed_lines": line_count - unique_count,
            "reduction_percentage": (line_count - unique_count) / line_count * 100 if line_count > 0 else 0
        }

        logger.info(f"Deduplication complete! Processed {line_count} lines, output {unique_count} lines.")
        logger.info(f"Removed {stats['removed_lines']} lines ({stats['reduction_percentage']:.2f}% reduction)")

        return stats

    def _process_batch(self, lines: List[str], retained_embeddings: List[np.ndarray],
                      retained_texts: List[str]) -> List[Tuple[str, np.ndarray]]:
        """
        Process a batch of lines for deduplication.

        Args:
            lines: List of text lines to process
            retained_embeddings: List of embeddings for already-retained texts
            retained_texts: List of already-retained texts

        Returns:
            List of tuples (text, embedding) for unique lines
        """
        if len(lines) == 0:
            return []

        # Encode the batch of texts
        embs = self.model.encode(lines, convert_to_numpy=True)

        # Normalize embeddings to unit vectors for cosine similarity
        embs = embs / np.linalg.norm(embs, axis=1, keepdims=True)

        results = []

        # If no retained embeddings yet, keep all
        if len(retained_embeddings) == 0:
            for i, line in enumerate(lines):
                results.append((line, embs[i]))
            return results

        # Stack retained embeddings into matrix for efficient computation
        retained_matrix = np.vstack(retained_embeddings)

        for i, line in enumerate(lines):
            emb = embs[i]

            # Calculate cosine similarities with retained texts
            # Since embeddings are normalized, dot product gives cosine similarity
            similarities = np.dot(retained_matrix, emb)
            max_similarity = np.max(similarities) if len(similarities) > 0 else 0

            # Keep if similarity is below threshold
            if max_similarity < self.similarity_threshold:
                results.append((line, emb))

        return results

    def deduplicate_from_memory(self, texts: List[str]) -> List[str]:
        """
        Perform semantic deduplication on a list of texts in memory.

        Args:
            texts: List of text strings to deduplicate

        Returns:
            Deduplicated list of text strings
        """
        retained_embeddings = []
        retained_texts = []

        for text in tqdm(texts, desc="Deduplicating"):
            if not text.strip():
                continue

            # Encode the text
            emb = self.model.encode([text], convert_to_numpy=True)
            emb = emb / np.linalg.norm(emb, axis=1, keepdims=True)[0]  # Normalize

            # Calculate similarities with retained texts
            if len(retained_embeddings) > 0:
                retained_matrix = np.vstack(retained_embeddings)
                similarities = np.dot(retained_matrix, emb)
                max_similarity = np.max(similarities) if len(similarities) > 0 else 0

                # Only add if not too similar to existing texts
                if max_similarity < self.similarity_threshold:
                    retained_texts.append(text)
                    retained_embeddings.append(emb)
            else:
                # First text, always add
                retained_texts.append(text)
                retained_embeddings.append(emb)

        return retained_texts