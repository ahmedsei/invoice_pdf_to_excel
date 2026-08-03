"""
Cloud Destination Endpoints


Endpoints for the Microsoft Excel Online and Google Sheets destinations
(the "Where should this invoice be saved?" workflow).

Routes:
- GET  /api/v1/destinations/{provider}/auth-url   — Get OAuth authorization URL
- GET  /api/v1/destinations/{provider}/callback   — OAuth callback
- GET  /api/v1/destinations/{provider}/status    — Check connection status
- GET  /api/v1/destinations/{provider}/workbooks — List available workbooks/sheets
- POST /api/v1/destinations/{provider}/append    — Append invoice row
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.cloud_destination import (
    AppendRequest,
    AppendResponse,
    AuthUrlRequest,
    AuthUrlResponse,
    ConnectionStatusResponse,
    DestinationItem,
    ListDestinationsResponse,
)
from app.services.cloud_destination_service import (
    PROVIDER_GOOGLE,
    PROVIDER_MICROSOFT,
    SUPPORTED_PROVIDERS,
    CloudDestinationError,
    ProviderNotConfiguredError,
    ProviderNotConnectedError,
    append_invoice,
    build_auth_url,
    get_connected_account,
    handle_callback,
    is_connected,
    list_destinations,
)

from app.utils.exceptions import NotFoundError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Cloud Destinations"])

# Import the shared job store from the extract module
from app.api.v1.extract import _job_store


def _validate_provider(provider: str) -> None:
    """Raise a 404 if the provider is not supported."""
    if provider not in SUPPORTED_PROVIDERS:
        raise NotFoundError(
            resource="Provider",
            details={"provider": provider, "supported": sorted(SUPPORTED_PROVIDERS)},
        )


@router.get("/destinations/{provider}/auth-url", response_model=AuthUrlResponse)
async def get_auth_url(
    provider: str,
    email: str = Query(..., description="User email to correlate the callback"),
):
    """
    Generate an OAuth authorization URL for a provider.

    The user is redirected to this URL to authorize the app to access their
    Microsoft Excel Online or Google Sheets account.
    """
    _validate_provider(provider)
    try:
        auth_url = build_auth_url(provider, email)
    except ProviderNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except CloudDestinationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return AuthUrlResponse(auth_url=auth_url)


@router.get("/destinations/{provider}/callback")
async def oauth_callback(
    provider: str,
    code: str = Query(..., description="OAuth authorization code"),
    state: str = Query(..., description="OAuth state value"),
):
    """
    OAuth callback endpoint.

    The provider redirects the user here after authorization. The code is
    exchanged for tokens, which are stored in memory keyed by the user's email.
    The user is then redirected back to the frontend.
    """
    _validate_provider(provider)
    try:
        user_email, _ = await handle_callback(provider, code, state)
    except CloudDestinationError as exc:
        logger.error("OAuth callback failed for %s: %s", provider, exc)
        return RedirectResponse(
            url=f"/?destination_error={provider}&message=connection_failed",
            status_code=302,
        )

    # Redirect back to the frontend upload page with a success indicator
    return RedirectResponse(
        url=f"/upload?destination={provider}&connected=1&email={user_email}",
        status_code=302,
    )


@router.get("/destinations/{provider}/status", response_model=ConnectionStatusResponse)
async def connection_status(
    provider: str,
    email: str = Query(..., description="User email"),
):
    """Check whether the user has connected their account for a provider."""
    _validate_provider(provider)
    account = get_connected_account(provider, email)
    return ConnectionStatusResponse(
        provider=provider,
        connected=account is not None,
        email=email,
        account_email=account.get("account_email") if account else None,
        account_name=account.get("account_name") if account else None,
    )



@router.get(
    "/destinations/{provider}/workbooks", response_model=ListDestinationsResponse
)
async def list_workbooks(
    provider: str,
    email: str = Query(..., description="User email"),
):
    """
    List the available workbooks (Microsoft) or spreadsheets (Google) for a user.
    """
    _validate_provider(provider)
    try:
        items = await list_destinations(provider, email)
    except ProviderNotConnectedError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except CloudDestinationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    destinations = [
        DestinationItem(
            id=item["id"],
            name=item["name"],
            type=item["type"],
            web_url=item.get("web_url"),
        )
        for item in items
    ]
    return ListDestinationsResponse(provider=provider, destinations=destinations)


@router.post("/destinations/{provider}/append", response_model=AppendResponse)
async def append_to_destination(
    provider: str,
    request: AppendRequest,
    email: str = Query(..., description="User email"),
    db: Session = Depends(get_db),
):
    """
    Append an extracted invoice as a new row to a cloud destination.

    The invoice data is looked up from the extraction job store and appended
    to the selected workbook (Microsoft) or spreadsheet (Google) using the
    canonical vendor workbook row schema.
    """
    _validate_provider(provider)

    # Look up the extraction job
    job = _job_store.get(request.job_id)
    if not job:
        raise NotFoundError(
            resource="Job",
            details={
                "job_id": request.job_id,
                "message": "The job may have expired. Please re-upload the invoice.",
            },
        )
    invoice = job.get("data")
    if not invoice:
        raise NotFoundError(
            resource="Extracted data",
            details={"job_id": request.job_id},
        )

    try:
        result = await append_invoice(
            provider=provider,
            user_email=email,
            destination_id=request.destination_id,
            invoice=invoice,
            sheet_name=request.sheet_name,
        )
    except ProviderNotConnectedError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    except CloudDestinationError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    logger.info(
        "Invoice appended to cloud destination",
        extra={
            "provider": provider,
            "job_id": request.job_id,
            "destination_id": request.destination_id,
            "sheet": result.get("sheet"),
            "row": result.get("row"),
        },
    )

    return AppendResponse(
        success=True,
        destination=result.get("destination", provider),
        sheet=result.get("sheet", ""),
        row=result.get("row", 0),
        web_url=result.get("web_url"),
    )
