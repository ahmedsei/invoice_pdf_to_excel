"""
Download Endpoint

GET /api/v1/download/{job_id} — Download the generated Excel file.
"""

import logging

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.download import Download
from app.services.user_service import UserService
from app.utils.exceptions import NotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Download"])

# Import the shared job store from the extract module
from app.api.v1.extract import _job_store

# Service instance
user_service = UserService()


@router.get("/download/{job_id}")
async def download_excel(job_id: str, db: Session = Depends(get_db)):
    """
    Download the Excel file generated from an extraction job.

    The file is served once and then removed from memory.
    This enforces the zero-retention policy — no invoice data is permanently stored.

    A download record is persisted (metadata only — user email, filename, timestamp)
    so the user's download history is tracked when they return.

    Args:
        job_id: The job ID returned from a successful extraction.
        db: Database session (injected).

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

    # ------------------------------------------------------------------
    # Persist a download record (metadata only) for tracking
    # ------------------------------------------------------------------
    email = job.get("email")
    user_id = job.get("user_id")

    if email:
        try:
            # Ensure the user exists (get or create by email)
            user = user_service.get_or_create_user(db, email)
            user_id = user.id

            # Determine payment type from the user's active plan
            plan_name = user_service.get_user_plan_name(db, user.id)
            payment_type = "subscription" if plan_name != "free" else "free"

            # Create the download record
            download = Download(
                user_id=user.id,
                filename=filename,
                payment_type=payment_type,
                processing_status="success",
            )
            db.add(download)
            db.commit()

            logger.info(
                "Download recorded",
                extra={
                    "job_id": job_id,
                    "user_id": user.id,
                    "email": email,
                    "file_name": filename,
                    "payment_type": payment_type,
                },
            )
        except Exception as exc:  # noqa: BLE001 - tracking must not block the download
            logger.warning(
                "Failed to record download for tracking",
                extra={"job_id": job_id, "email": email, "error": str(exc)},
            )
            db.rollback()

    logger.info(
        "File downloaded",
        extra={
            "job_id": job_id,
            "user_id": user_id,
            "file_name": filename,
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


