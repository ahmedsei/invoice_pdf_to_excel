"""
Export Endpoint

POST /api/v1/export — Generate an Excel file from a previous extraction job.
"""

import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.extract import ExportRequest, ExportResponse
from app.utils.exceptions import NotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Export"])

# Import the shared job store from the extract module
from app.api.v1.extract import _job_store


@router.post("/export", response_model=ExportResponse)
async def export_excel(
    request: ExportRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Generate an Excel file from a previous extraction job.

    Args:
        request: Export request containing the job ID.
        db: Database session (injected).

    Returns:
        ExportResponse with a download URL for the Excel file.

    Raises:
        NotFoundError: If the job ID is not found or has expired.
    """
    job = _job_store.get(request.job_id)
    if not job:
        raise NotFoundError(
            resource="Job",
            details={
                "job_id": request.job_id,
                "message": "The job may have expired. Please re-upload the invoice.",
            },
        )

    # Generate download URL
    download_url = f"/api/v1/download/{request.job_id}"
    filename = f"{job['filename'].replace('.pdf', '')}_extracted.xlsx"

    logger.info(
        "Export requested",
        extra={
            "job_id": request.job_id,
            "filename": filename,
        },
    )

    return ExportResponse(
        success=True,
        download_url=download_url,
        filename=filename,
    )
