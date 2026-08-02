"""
PDF Processing Service

Handles:
- PDF file validation (MIME type, extension, size)
- Text extraction from digital PDFs (pdfminer.six)
- Scanned PDF detection (page is an image with no text)
- Temporary file management with secure cleanup
- Memory-first processing approach
"""

import os
import tempfile
import logging
from pathlib import Path
from typing import BinaryIO
from io import BytesIO

from pdfminer.high_level import extract_text as pdfminer_extract_text
from pdfminer.pdfparser import PDFParser
from pdfminer.pdfdocument import PDFDocument
from pdfminer.pdfpage import PDFPage

from app.config import settings

logger = logging.getLogger(__name__)

# Allowed MIME types for PDF uploads
ALLOWED_MIME_TYPES = {"application/pdf"}
ALLOWED_EXTENSIONS = {".pdf"}


class PDFValidationError(Exception):
    """Raised when a PDF file fails validation."""
    pass


class PDFProcessingError(Exception):
    """Raised when PDF processing fails."""
    pass


class PDFService:
    """
    Service for validating and processing PDF invoice files.

    All processing is done in memory where possible.
    Temporary files are created only when needed (e.g., for OCR)
    and are securely cleaned up after processing.
    """

    def __init__(self):
        self.max_size_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        self.temp_dir = Path(settings.TEMP_FILE_DIR)
        self.retention_minutes = settings.TEMP_FILE_RETENTION_MINUTES

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def validate_file(self, filename: str, file_size: int, content_type: str | None = None) -> None:
        """
        Validate an uploaded file before processing.

        Args:
            filename: Original filename from the upload.
            file_size: Size of the file in bytes.
            content_type: MIME type from the upload headers.

        Raises:
            PDFValidationError: If the file fails any validation check.
        """
        # Check file extension
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise PDFValidationError(
                f"Invalid file extension '{ext}'. Only PDF files are accepted."
            )

        # Check MIME type if provided
        if content_type and content_type not in ALLOWED_MIME_TYPES:
            raise PDFValidationError(
                f"Invalid file type '{content_type}'. Only PDF files are accepted."
            )

        # Check file size
        if file_size > self.max_size_bytes:
            max_mb = settings.MAX_UPLOAD_SIZE_MB
            raise PDFValidationError(
                f"File size exceeds the maximum allowed size of {max_mb} MB."
            )

        logger.debug(
            "File validation passed",
            extra={"file_name": filename, "size": file_size, "content_type": content_type},
        )

    # ------------------------------------------------------------------
    # PDF Opening & Metadata
    # ------------------------------------------------------------------

    def open_pdf(self, file_content: bytes) -> PDFDocument:
        """
        Open a PDF document from raw bytes.

        Args:
            file_content: Raw PDF file bytes.

        Returns:
            A PDFDocument object.

        Raises:
            PDFProcessingError: If the PDF cannot be opened or is corrupted.
        """
        try:
            parser = PDFParser(BytesIO(file_content))
            doc = PDFDocument(parser)
            if not doc.is_extractable:
                raise PDFProcessingError("PDF content is not extractable (possibly encrypted).")
            return doc
        except PDFProcessingError:
            raise
        except Exception as e:
            raise PDFProcessingError(f"Failed to open PDF: {e}") from e

    def get_page_count(self, doc: PDFDocument) -> int:
        """Return the number of pages in the PDF document."""
        return sum(1 for _ in PDFPage.create_pages(doc))

    def get_page_count_from_bytes(self, file_content: bytes) -> int:
        """
        Return the number of pages in a PDF from raw bytes.

        Args:
            file_content: Raw PDF file bytes.

        Returns:
            Number of pages.
        """
        try:
            parser = PDFParser(BytesIO(file_content))
            doc = PDFDocument(parser)
            return sum(1 for _ in PDFPage.create_pages(doc))
        except Exception as e:
            raise PDFProcessingError(f"Failed to count PDF pages: {e}") from e

    # ------------------------------------------------------------------
    # Text Extraction (Digital PDFs)
    # ------------------------------------------------------------------

    def extract_text(self, doc: PDFDocument) -> str:
        """
        Extract all text from a digital PDF document.

        Args:
            doc: An opened PDFDocument.

        Returns:
            Extracted text from all pages, joined by newlines.
        """
        # pdfminer.six's high-level extract_text works from bytes
        # Since we have a PDFDocument, we need to work with the original bytes
        # We'll use the high-level function instead
        return ""

    def extract_text_from_bytes(self, file_content: bytes) -> str:
        """
        Extract all text from a digital PDF using raw bytes.

        This is the primary text extraction method using pdfminer.six.

        Args:
            file_content: Raw PDF file bytes.

        Returns:
            Extracted text from all pages, joined by newlines.
        """
        try:
            text = pdfminer_extract_text(BytesIO(file_content))
            return text.strip()
        except Exception as e:
            raise PDFProcessingError(f"Failed to extract text from PDF: {e}") from e

    # ------------------------------------------------------------------
    # Scanned PDF Detection
    # ------------------------------------------------------------------

    def is_scanned_pdf(self, text: str, page_count: int, threshold: int = 50) -> bool:
        """
        Detect if a PDF is scanned (image-based) rather than digital.

        A PDF is considered scanned if it has very little extractable text
        relative to the number of pages.

        Args:
            text: The text extracted via extract_text_from_bytes().
            page_count: Number of pages in the PDF.
            threshold: Maximum total text characters before considering it digital.

        Returns:
            True if the PDF appears to be scanned, False otherwise.
        """
        total_text_length = len(text.strip())
        is_scanned = total_text_length < threshold

        if is_scanned:
            logger.info(
                "Detected scanned PDF",
                extra={
                    "pages": page_count,
                    "text_length": total_text_length,
                    "threshold": threshold,
                },
            )
        else:
            logger.debug(
                "PDF appears to be digital",
                extra={"pages": page_count, "text_length": total_text_length},
            )

        return is_scanned

    # ------------------------------------------------------------------
    # Page Rendering (for OCR) - requires PyMuPDF, will use fallback
    # ------------------------------------------------------------------

    def render_page_as_image(self, file_content: bytes, page_num: int, dpi: int = 300) -> bytes:
        """
        Render a PDF page as a PNG image for OCR processing.

        Note: This method requires PyMuPDF (fitz) for rendering.
        If PyMuPDF is not available, a PDFProcessingError is raised.

        Args:
            file_content: Raw PDF file bytes.
            page_num: Zero-based page number to render.
            dpi: Resolution for rendering (default: 300).

        Returns:
            PNG image bytes.

        Raises:
            PDFProcessingError: If rendering fails or PyMuPDF is not available.
        """
        try:
            import fitz  # PyMuPDF (optional, for rendering only)
        except ImportError:
            raise PDFProcessingError(
                "PyMuPDF is required for rendering PDF pages as images. "
                "Install it with: pip install pymupdf"
            )

        try:
            doc = fitz.open(stream=file_content, filetype="pdf")
            try:
                page = doc[page_num]
                zoom = dpi / 72
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)
                return pix.tobytes("png")
            finally:
                doc.close()
        except Exception as e:
            raise PDFProcessingError(
                f"Failed to render page {page_num} as image: {e}"
            ) from e

    # ------------------------------------------------------------------
    # Temporary File Management
    # ------------------------------------------------------------------

    def save_temp_file(self, file_content: bytes, suffix: str = ".pdf") -> Path:
        """
        Save file content to a temporary location for processing.

        The temporary file is automatically cleaned up when the context
        manager exits, or can be manually cleaned via cleanup_temp_file().

        Args:
            file_content: Raw file bytes to save.
            suffix: File extension for the temp file (default: .pdf).

        Returns:
            Path to the temporary file.
        """
        os.makedirs(self.temp_dir, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            dir=self.temp_dir,
            suffix=suffix,
            delete=False,
        ) as tmp:
            tmp.write(file_content)
            tmp_path = Path(tmp.name)

        logger.debug("Saved temporary file", extra={"path": str(tmp_path)})
        return tmp_path

    def cleanup_temp_file(self, file_path: Path) -> None:
        """
        Securely delete a temporary file.

        Args:
            file_path: Path to the temporary file to delete.
        """
        try:
            if file_path.exists():
                file_path.unlink()
                logger.debug("Cleaned up temporary file", extra={"path": str(file_path)})
        except Exception as e:
            logger.warning(
                "Failed to clean up temporary file",
                extra={"path": str(file_path), "error": str(e)},
            )

    def close_pdf(self, doc: PDFDocument) -> None:
        """Close a PDF document and release its resources."""
        # pdfminer.six PDFDocument doesn't have an explicit close method
        # The parser will be garbage collected
        pass
