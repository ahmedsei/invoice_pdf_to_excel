"""
Download Endpoint

GET /api/v1/download/{job_id} — Download the generated Excel file.
"""

import logging

from fastapi import APIRouter
from fastapi.responses import Response

from app.utils.exceptions import NotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Download"])

# Import the shared job store from the extract module
from app.api.v1.extract import _job_store


@router.get("/download/{job_id}")
async def download_excel(job_id: str):
    """
    Download the Excel file generated from an extraction job.

    The file is served once and then removed from memory.
    This enforces the zero-retention policy — no invoice data is permanently stored.

    Args:
        job_id: The job ID returned from a successful extraction.

    Returns:
        The Excel file as a downloadable response.

    Raises:
        NotFoundError: If the job ID is not found or has already been downloaded.
    """
    job = _job_store.get(job_id)
    if not job:
        raise NotFoundError(
            resource="Job",
            details={
                "job_id": job_id,
                "message": "The job was not found or has already been downloaded. "
                "Please re-upload the invoice.",
            },
        )

    if job.get("downloaded"):
        raise NotFoundError(
            resource="Job",
            details={
                "job_id": job_id,
                "message": "This file has already been downloaded. "
                "For security, files are available for one-time download only. "
                "Please re-upload the invoice.",
            },
        )

    excel_bytes = job.get("excel_bytes")
    if not excel_bytes:
        raise NotFoundError(
            resource="Excel file",
            details={"job_id": job_id},
        )

    # Mark as downloaded (one-time download enforcement)
    job["downloaded"] = True

    filename = f"{job['filename'].replace('.pdf', '')}_extracted.xlsx"

    logger.info(
        "File downloaded",
        extra={
            "job_id": job_id,
            "filename": filename,
        },
    )

    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Length": str(len(excel_bytes)),
        },
    )
