"""
OCR Service

Handles Optical Character Recognition for scanned PDF invoices.
Uses EasyOCR with OpenCV preprocessing for optimal text extraction.

Key features:
- EasyOCR integration with GPU support when available
- OpenCV image preprocessing (grayscale, thresholding, denoising)
- OCR fallback for scanned invoices
- Temporary image cleanup after processing
"""

import logging
from io import BytesIO
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from app.config import settings

logger = logging.getLogger(__name__)


class OCRService:
    """
    Service for performing OCR on scanned invoice images.

    The EasyOCR reader is lazily initialized on first use to avoid
    loading the model at import time.
    """

    def __init__(self):
        self._reader = None
        self.timeout = settings.OCR_TIMEOUT_SECONDS

    # ------------------------------------------------------------------
    # Lazy Reader Initialization
    # ------------------------------------------------------------------

    @property
    def reader(self):
        """Lazy-loaded EasyOCR reader instance."""
        if self._reader is None:
            import easyocr
            logger.info("Initializing EasyOCR reader (this may take a moment)...")
            # Use GPU if available, otherwise CPU
            self._reader = easyocr.Reader(
                ["en"],
                gpu=True,
                verbose=False,
            )
            logger.info("EasyOCR reader initialized")
        return self._reader

    # ------------------------------------------------------------------
    # Image Preprocessing
    # ------------------------------------------------------------------

    def preprocess_image(self, image_bytes: bytes) -> np.ndarray:
        """
        Preprocess an image for better OCR accuracy.

        Steps:
        1. Convert PIL image to OpenCV format
        2. Convert to grayscale
        3. Apply adaptive thresholding
        4. Denoise

        Args:
            image_bytes: Raw PNG image bytes (from PDF page rendering).

        Returns:
            Preprocessed image as a numpy array.
        """
        # Load image
        pil_image = Image.open(BytesIO(image_bytes))
        img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Apply adaptive thresholding to handle varying lighting
        # This helps with scanned documents that have shadows or uneven lighting
        thresholded = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,  # Block size
            2,   # Constant subtracted from mean
        )

        # Denoise to remove speckles
        denoised = cv2.fastNlMeansDenoising(thresholded, h=30)

        logger.debug("Image preprocessing complete")
        return denoised

    # ------------------------------------------------------------------
    # OCR Execution
    # ------------------------------------------------------------------

    def extract_text_from_image(self, image_bytes: bytes) -> str:
        """
        Extract text from a single image using OCR.

        Args:
            image_bytes: Raw PNG image bytes.

        Returns:
            Extracted text string.
        """
        # Preprocess the image
        processed_img = self.preprocess_image(image_bytes)

        # Run OCR
        results = self.reader.readtext(processed_img)

        # Combine results, sorted by vertical position (top to bottom)
        # Each result is (bbox, text, confidence)
        sorted_results = sorted(results, key=lambda r: r[0][0][1])  # Sort by y-coordinate

        text_lines: list[str] = []
        for bbox, text, confidence in sorted_results:
            if confidence > 0.3:  # Filter low-confidence results
                text_lines.append(text.strip())

        extracted = "\n".join(text_lines)
        logger.debug(
            "OCR extraction complete",
            extra={"text_length": len(extracted), "lines": len(text_lines)},
        )
        return extracted

    def extract_text_from_multiple_images(self, image_bytes_list: list[bytes]) -> str:
        """
        Extract text from multiple images (e.g., multi-page scanned PDF).

        Args:
            image_bytes_list: List of raw PNG image bytes, one per page.

        Returns:
            Combined extracted text from all pages.
        """
        all_text: list[str] = []
        for i, image_bytes in enumerate(image_bytes_list):
            page_text = self.extract_text_from_image(image_bytes)
            if page_text.strip():
                all_text.append(page_text.strip())

        return "\n\n--- Page Break ---\n\n".join(all_text)
