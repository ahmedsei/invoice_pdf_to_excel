"""
Extract Endpoint

POST /api/v1/extract — Upload a financial document (PDF) and extract structured data.

Part of DocuFin — Financial Document Processing Platform.
Currently supports invoices, with receipts, bank statements, purchase orders,
tax documents, and payroll coming soon.
"""

import time
import logging

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.extract import ExtractResponse, ExtractedDataSchema, LineItemSchema
from app.services.extraction_service import ExtractionService
from app.services.excel_service import ExcelService
from app.services.ocr_service import OCRService
from app.services.pdf_service import PDFService, PDFValidationError, PDFProcessingError
from app.services.user_service import UserService
from app.utils.exceptions import (
    ExtractionError,
    FileTooLargeError,
    FileValidationError,
    RateLimitError,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Extract"])

# Service instances
pdf_service = PDFService()
ocr_service = OCRService()
extraction_service = ExtractionService()
excel_service = ExcelService()
user_service = UserService()

# In-memory job store (ephemeral — no persistence)
# Maps job_id -> {"data": ExtractedInvoice, "excel_bytes": bytes, "downloaded": bool}
_job_store: dict[str, dict] = {}


@router.post("/extract", response_model=ExtractResponse)
async def extract_invoice(
    file: UploadFile = File(..., description="PDF invoice file to process"),
    email: str = Form(None, description="User email for identification and usage tracking (optional for extraction, required for download)"),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload a PDF invoice and extract structured data.

    The uploaded file is processed entirely in memory.
    No invoice content is permanently stored — only metadata (user email, job ID, timestamp).

    Args:
        file: The PDF file to process (max 20MB).
        email: User email for identification and quota tracking (optional).
        db: Database session (injected).

    Returns:
        ExtractResponse with extracted invoice data and a job ID.

    Raises:
        FileValidationError: If the file is not a valid PDF or exceeds size limits.
        ExtractionError: If PDF processing or data extraction fails.
    """
    start_time = time.time()

    # ------------------------------------------------------------------
    # 1. Identify user and check quota (if email provided)
    # ------------------------------------------------------------------
    user_id = None
    if email:
        user = await user_service.get_or_create_user(db, email)
        user_id = user.id

        if not await user_service.check_quota(db, user.id):
            raise RateLimitError(
                message="You have exceeded your monthly conversion limit. "
                "Please upgrade your plan to continue."
            )

    # ------------------------------------------------------------------
    # 2. Validate the uploaded file
    # ------------------------------------------------------------------
    file_content = await file.read()
    file_size = len(file_content)

    try:
        pdf_service.validate_file(
            filename=file.filename or "invoice.pdf",
            file_size=file_size,
            content_type=file.content_type,
        )
    except PDFValidationError as e:
        raise FileValidationError(message=str(e))

    # ------------------------------------------------------------------
    # 3. Process the PDF
    # ------------------------------------------------------------------
    try:
        # Extract text using pdfminer.six (pure Python, no DLL issues)
        text = pdf_service.extract_text_from_bytes(file_content)
        page_count = pdf_service.get_page_count_from_bytes(file_content)
        is_scanned = pdf_service.is_scanned_pdf(text, page_count)

        if is_scanned:
            logger.info("Processing scanned PDF via OCR", extra={"user_id": user_id})
            # Render pages as images and run OCR
            image_bytes_list: list[bytes] = []
            for page_num in range(page_count):
                img_bytes = pdf_service.render_page_as_image(file_content, page_num)
                image_bytes_list.append(img_bytes)

            text = ocr_service.extract_text_from_multiple_images(image_bytes_list)

    except PDFProcessingError as e:
        raise ExtractionError(message=str(e))

    # ------------------------------------------------------------------
    # 4. Extract structured data
    # ------------------------------------------------------------------
    invoice = extraction_service.extract(text)

    # ------------------------------------------------------------------
    # 5. Generate Excel in memory
    # ------------------------------------------------------------------
    excel_bytes = excel_service.generate(invoice)

    # ------------------------------------------------------------------
    # 6. Store job result (ephemeral — in memory only)
    # ------------------------------------------------------------------
    import uuid
    job_id = str(uuid.uuid4())
    _job_store[job_id] = {
        "data": invoice,
        "excel_bytes": excel_bytes,
        "downloaded": False,
        "user_id": user_id,
        "email": email,
        "filename": file.filename or "invoice",
    }

    # ------------------------------------------------------------------
    # 7. Track usage (if email provided)
    # ------------------------------------------------------------------
    if email and user_id:
        await user_service.increment_usage(db, user_id)

    # ------------------------------------------------------------------
    # 8. Build response
    # ------------------------------------------------------------------
    processing_time = int((time.time() - start_time) * 1000)

    logger.info(
        "Invoice processed successfully",
        extra={
            "user_id": user_id,
            "job_id": job_id,
            "processing_time_ms": processing_time,
            "is_scanned": is_scanned,
        },
    )

    return ExtractResponse(
        success=True,
        job_id=job_id,
        data=ExtractedDataSchema(
            invoice_number=invoice.invoice_number,
            invoice_date=invoice.invoice_date,
            vendor_name=invoice.vendor_name,
            customer_name=invoice.customer_name,
            line_items=[
                LineItemSchema(
                    description=item.description,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    total=item.total,
                    confidence=item.confidence,
                )
                for item in invoice.line_items
            ],
            subtotal=invoice.subtotal,
            tax_amount=invoice.tax_amount,
            total_amount=invoice.total_amount,
            currency=invoice.currency,
            confidence_scores=invoice.confidence_scores,
            missing_fields=invoice.missing_fields,
        ),
        processing_time_ms=processing_time,
    )
