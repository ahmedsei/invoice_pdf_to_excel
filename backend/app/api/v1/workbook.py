"""
Workbook Append Endpoint

POST /api/v1/workbook/append — Append extracted invoice data to an existing
Excel workbook (the "Vendor Workbook" feature).

This is the first destination in the "Where should this invoice be saved?"
workflow. It supports appending to a local .xlsx file. Cloud destinations
(Microsoft Excel Online, Google Sheets) are provided by the cloud
destinations module while reusing the same canonical row schema defined in
the workbook service.

"""

import asyncio
import logging
import uuid

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.extract import WorkbookAppendResponse
from app.services.workbook_service import WorkbookAppendError, WorkbookService
from app.utils.exceptions import FileValidationError, NotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Workbook"])

# Service instance
workbook_service = WorkbookService()

# Import the shared job store from the extract module
from app.api.v1.extract import _job_store


@router.post("/workbook/append", response_model=WorkbookAppendResponse)
async def append_to_workbook(
    file: UploadFile = File(..., description="Existing Excel workbook (.xlsx) to append to"),
    job_id: str = Form(..., description="Job ID from a successful extraction"),
    sheet_name: str = Form(None, description="Optional worksheet name to append to"),
    db: Session = Depends(get_db),
):
    """
    Append extracted invoice data to an existing Excel workbook.

    The uploaded workbook is loaded in memory, a new row is appended with the
    extracted invoice data, and the updated workbook is returned for download.
    No file is permanently stored.

    Args:
        file: The existing .xlsx workbook to append to.
        job_id: The job ID from a successful extraction.
        sheet_name: Optional worksheet name. Defaults to the active sheet.
        db: Database session (injected).

    Returns:
        WorkbookAppendResponse with a download URL for the updated workbook.

    Raises:
        NotFoundError: If the job ID is not found or has expired.
        FileValidationError: If the uploaded file is not a valid .xlsx workbook.
    """
    # ------------------------------------------------------------------
    # 1. Validate the uploaded workbook file
    # ------------------------------------------------------------------
    filename = file.filename or "workbook.xlsx"
    if not filename.lower().endswith((".xlsx", ".xlsm")):
        raise FileValidationError(
            message="Please upload a valid Excel workbook (.xlsx) file."
        )

    file_content = asyncio.run(file.read())
    if not file_content:
        raise FileValidationError(message="The uploaded workbook is empty.")

    # ------------------------------------------------------------------
    # 2. Look up the extraction job
    # ------------------------------------------------------------------
    job = _job_store.get(job_id)
    if not job:
        raise NotFoundError(
            resource="Job",
            details={
                "job_id": job_id,
                "message": "The job may have expired. Please re-upload the invoice.",
            },
        )

    invoice = job.get("data")
    if not invoice:
        raise NotFoundError(
            resource="Extracted data",
            details={"job_id": job_id},
        )

    # ------------------------------------------------------------------
    # 3. Append the invoice to the workbook
    # ------------------------------------------------------------------
    try:
        updated_bytes = workbook_service.append_invoice(
            workbook_bytes=file_content,
            invoice=invoice,
            sheet_name=sheet_name,
        )
    except WorkbookAppendError as exc:
        raise FileValidationError(message=str(exc))

    # ------------------------------------------------------------------
    # 4. Store the updated workbook for download
    # ------------------------------------------------------------------
    download_job_id = str(uuid.uuid4())
    base_name = filename.rsplit(".", 1)[0]
    updated_filename = f"{base_name}_updated.xlsx"

    _job_store[download_job_id] = {
        "data": invoice,
        "excel_bytes": updated_bytes,
        "downloaded": False,
        "user_id": job.get("user_id"),
        "email": job.get("email"),
        "filename": updated_filename,
    }

    download_url = f"/api/v1/download/{download_job_id}"

    logger.info(
        "Invoice appended to workbook",
        extra={
            "job_id": job_id,
            "download_job_id": download_job_id,
            "sheet_name": sheet_name,
            "invoice_number": invoice.invoice_number,
        },
    )

    return WorkbookAppendResponse(
        success=True,
        download_url=download_url,
        filename=updated_filename,
        sheet_name=sheet_name or "active",
        row_number=0,  # Row number is computed at download time; kept for API compatibility
    )
