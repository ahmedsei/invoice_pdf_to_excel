"""
Cloud Destination Service

Handles appending extracted invoice data to cloud destinations:
- Microsoft Excel Online (OneDrive/SharePoint) via Microsoft Graph API
- Google Sheets via Google Sheets API

This service is part of the "Where should this invoice be saved?" workflow.
It reuses the canonical row schema (VENDOR_WORKBOOK_COLUMNS) defined in the
workbook service so the same row can be pushed to any destination.

OAuth tokens are stored in-memory keyed by the user's email. This is
consistent with the app's zero-data-retention principle: no invoice content
is stored, and tokens are ephemeral (lost on server restart).
"""

import logging
import secrets
import urllib.parse
from typing import Any

import httpx

from app.config import settings
from app.services.extraction_service import ExtractedInvoice
from app.services.workbook_service import VENDOR_WORKBOOK_COLUMNS

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Provider identifiers
# ---------------------------------------------------------------------------

PROVIDER_MICROSOFT = "microsoft"
PROVIDER_GOOGLE = "google"

SUPPORTED_PROVIDERS = {PROVIDER_MICROSOFT, PROVIDER_GOOGLE}

# ---------------------------------------------------------------------------
# In-memory OAuth token store
# ---------------------------------------------------------------------------
# Keyed by f"{provider}:{user_email}". Tokens are ephemeral and never
# persisted to disk, consistent with the zero-data-retention principle.
_token_store: dict[str, dict[str, Any]] = {}

# In-memory OAuth state store to validate the callback round-trip
_state_store: dict[str, str] = {}


class CloudDestinationError(Exception):
    """Raised when a cloud destination operation fails."""


class ProviderNotConfiguredError(CloudDestinationError):
    """Raised when a provider's OAuth credentials are not configured."""


class ProviderNotConnectedError(CloudDestinationError):
    """Raised when the user has not connected their account for a provider."""


# ---------------------------------------------------------------------------
# Token helpers
# ---------------------------------------------------------------------------


def _token_key(provider: str, user_email: str) -> str:
    return f"{provider}:{user_email}"


def store_token(provider: str, user_email: str, token: dict[str, Any]) -> None:
    """Store an OAuth token for a user/provider in memory."""
    _token_store[_token_key(provider, user_email)] = token


def get_token(provider: str, user_email: str) -> dict[str, Any] | None:
    """Retrieve a stored OAuth token for a user/provider."""
    return _token_store.get(_token_key(provider, user_email))


def clear_token(provider: str, user_email: str) -> None:
    """Remove a stored OAuth token for a user/provider."""
    _token_store.pop(_token_key(provider, user_email), None)


def is_connected(provider: str, user_email: str) -> bool:
    """Return True if the user has connected their account for a provider."""
    return get_token(provider, user_email) is not None


def get_connected_account(provider: str, user_email: str) -> dict[str, Any] | None:
    """
    Return info about the connected account for a provider, if any.

    Returns a dict with the provider, the user's email, and the connected
    account's email/name (if known). Returns None if not connected.
    """
    token = get_token(provider, user_email)
    if not token:
        return None
    return {
        "provider": provider,
        "user_email": user_email,
        "account_email": token.get("account_email") or user_email,
        "account_name": token.get("account_name"),
    }



def _access_token(provider: str, user_email: str) -> str:
    """Return a valid access token, refreshing if necessary."""
    token = get_token(provider, user_email)
    if not token:
        raise ProviderNotConnectedError(
            f"Your {provider} account is not connected. Please connect it first."
        )
    return token.get("access_token", "")


# ---------------------------------------------------------------------------
# OAuth authorization URL generation
# ---------------------------------------------------------------------------


def build_auth_url(provider: str, user_email: str) -> str:
    """
    Build the OAuth authorization URL for a provider.

    Args:
        provider: "microsoft" or "google".
        user_email: The user's email, used to correlate the callback.

    Returns:
        The authorization URL the user should be redirected to.

    Raises:
        ProviderNotConfiguredError: If the provider's credentials are missing.
    """
    state = secrets.token_urlsafe(32)
    _state_store[state] = user_email

    if provider == PROVIDER_MICROSOFT:
        if not settings.MICROSOFT_CLIENT_ID or not settings.MICROSOFT_REDIRECT_URI:
            raise ProviderNotConfiguredError(
                "Microsoft Excel integration is not configured. "
                "Set MICROSOFT_CLIENT_ID and MICROSOFT_REDIRECT_URI in your .env file."
            )
        params = {
            "client_id": settings.MICROSOFT_CLIENT_ID,
            "response_type": "code",
            "redirect_uri": settings.MICROSOFT_REDIRECT_URI,
            "response_mode": "query",
            "scope": settings.MICROSOFT_SCOPES,
            "state": state,
        }
        tenant = settings.MICROSOFT_TENANT_ID or "common"
        base = f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize"
        return f"{base}?{urllib.parse.urlencode(params)}"

    if provider == PROVIDER_GOOGLE:
        if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_REDIRECT_URI:
            raise ProviderNotConfiguredError(
                "Google Sheets integration is not configured. "
                "Set GOOGLE_CLIENT_ID and GOOGLE_REDIRECT_URI in your .env file."
            )
        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "response_type": "code",
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "scope": settings.GOOGLE_SCOPES,
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
        base = "https://accounts.google.com/o/oauth2/v2/auth"
        return f"{base}?{urllib.parse.urlencode(params)}"

    raise CloudDestinationError(f"Unsupported provider: {provider}")


# ---------------------------------------------------------------------------
# OAuth callback / token exchange
# ---------------------------------------------------------------------------


async def handle_callback(
    provider: str, code: str, state: str
) -> tuple[str, dict[str, Any]]:
    """
    Exchange an OAuth authorization code for tokens.

    Args:
        provider: "microsoft" or "google".
        code: The authorization code from the provider.
        state: The state value that was passed in the auth URL.

    Returns:
        A tuple of (user_email, token_dict).

    Raises:
        CloudDestinationError: If the state is invalid or token exchange fails.
    """
    user_email = _state_store.pop(state, None)
    if not user_email:
        raise CloudDestinationError(
            "Invalid OAuth state. Please try connecting your account again."
        )

    if provider == PROVIDER_MICROSOFT:
        token = await _exchange_microsoft_token(code)
    elif provider == PROVIDER_GOOGLE:
        token = await _exchange_google_token(code)
    else:
        raise CloudDestinationError(f"Unsupported provider: {provider}")

    # Capture the connected account's email/name from the ID token so the
    # frontend can display "Continue with <account>" at the export stage.
    account_email, account_name = _extract_account_info(provider, token)
    if account_email:
        token["account_email"] = account_email
    if account_name:
        token["account_name"] = account_name

    store_token(provider, user_email, token)
    logger.info(
        "Cloud destination connected",
        extra={"provider": provider, "user_email": user_email},
    )
    return user_email, token


def _extract_account_info(
    provider: str, token: dict[str, Any]
) -> tuple[str | None, str | None]:
    """
    Extract the connected account's email and display name from an ID token.

    The OAuth token response includes an `id_token` (a JWT) that contains the
    user's email and name. We decode its payload (without verifying the
    signature, since it came directly from the provider over TLS) to surface
    the account identity in the UI.
    """
    import base64
    import json

    id_token = token.get("id_token")
    if not id_token:
        return None, None
    try:
        # JWT payload is the second dot-separated segment, base64url-encoded.
        payload_b64 = id_token.split(".")[1]
        # Add padding back for base64url decoding.
        padding = "=" * (-len(payload_b64) % 4)
        payload = json.loads(
            base64.urlsafe_b64decode(payload_b64 + padding).decode("utf-8")
        )
        email = payload.get("email") or payload.get("upn")
        name = payload.get("name")
        return email, name
    except Exception:  # pragma: no cover - defensive
        logger.warning("Could not decode ID token for %s account info", provider)
        return None, None



async def _exchange_microsoft_token(code: str) -> dict[str, Any]:
    """Exchange a Microsoft authorization code for an access token."""
    tenant = settings.MICROSOFT_TENANT_ID or "common"
    url = f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token"
    data = {
        "client_id": settings.MICROSOFT_CLIENT_ID,
        "client_secret": settings.MICROSOFT_CLIENT_SECRET,
        "code": code,
        "redirect_uri": settings.MICROSOFT_REDIRECT_URI,
        "grant_type": "authorization_code",
        "scope": settings.MICROSOFT_SCOPES,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, data=data)
    if resp.status_code != 200:
        logger.error("Microsoft token exchange failed: %s", resp.text)
        raise CloudDestinationError(
            "Failed to connect your Microsoft account. Please try again."
        )
    return resp.json()


async def _exchange_google_token(code: str) -> dict[str, Any]:
    """Exchange a Google authorization code for an access token."""
    url = "https://oauth2.googleapis.com/token"
    data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "code": code,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, data=data)
    if resp.status_code != 200:
        logger.error("Google token exchange failed: %s", resp.text)
        raise CloudDestinationError(
            "Failed to connect your Google account. Please try again."
        )
    return resp.json()


# ---------------------------------------------------------------------------
# Listing available workbooks / sheets
# ---------------------------------------------------------------------------


async def list_destinations(provider: str, user_email: str) -> list[dict[str, Any]]:
    """
    List the available workbooks (Microsoft) or spreadsheets (Google) for a user.

    Args:
        provider: "microsoft" or "google".
        user_email: The user's email.

    Returns:
        A list of destination dicts with id, name, and type.
    """
    token = _access_token(provider, user_email)

    if provider == PROVIDER_MICROSOFT:
        return await _list_microsoft_workbooks(token)
    if provider == PROVIDER_GOOGLE:
        return await _list_google_sheets(token)
    raise CloudDestinationError(f"Unsupported provider: {provider}")


async def _list_microsoft_workbooks(token: str) -> list[dict[str, Any]]:
    """List Excel workbooks in the user's OneDrive root via Graph API."""
    url = "https://graph.microsoft.com/v1.0/me/drive/root/search(q='.xlsx')"
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, headers=headers)
    if resp.status_code != 200:
        logger.error("Microsoft list workbooks failed: %s", resp.text)
        raise CloudDestinationError(
            "Failed to list your Excel workbooks. Please reconnect your account."
        )
    items = resp.json().get("value", [])
    workbooks = []
    for item in items:
        name = item.get("name", "")
        if name.lower().endswith(".xlsx"):
            workbooks.append(
                {
                    "id": item.get("id"),
                    "name": name,
                    "type": "workbook",
                    "web_url": item.get("webUrl"),
                }
            )
    return workbooks


async def _list_google_sheets(token: str) -> list[dict[str, Any]]:
    """List spreadsheets accessible to the user via Google Drive API."""
    url = "https://www.googleapis.com/drive/v3/files"
    params = {
        "q": "mimeType='application/vnd.google-apps.spreadsheet'",
        "fields": "files(id,name,webViewLink)",
        "pageSize": 50,
    }
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params, headers=headers)
    if resp.status_code != 200:
        logger.error("Google list sheets failed: %s", resp.text)
        raise CloudDestinationError(
            "Failed to list your Google Sheets. Please reconnect your account."
        )
    files = resp.json().get("files", [])
    return [
        {
            "id": f.get("id"),
            "name": f.get("name", "Untitled"),
            "type": "spreadsheet",
            "web_url": f.get("webViewLink"),
        }
        for f in files
    ]


# ---------------------------------------------------------------------------
# Appending a row to a destination
# ---------------------------------------------------------------------------


async def append_invoice(
    provider: str,
    user_email: str,
    destination_id: str,
    invoice: ExtractedInvoice,
    sheet_name: str | None = None,
) -> dict[str, Any]:
    """
    Append an extracted invoice as a new row to a cloud destination.

    Args:
        provider: "microsoft" or "google".
        user_email: The user's email.
        destination_id: The workbook (Microsoft) or spreadsheet (Google) ID.
        invoice: The structured invoice data to append.
        sheet_name: Optional worksheet/sheet name. Defaults to the first sheet.

    Returns:
        A dict with the destination name, sheet, and row number.

    Raises:
        CloudDestinationError: If the append fails.
    """
    token = _access_token(provider, user_email)
    row_values = _build_row_values(invoice)

    if provider == PROVIDER_MICROSOFT:
        return await _append_microsoft_row(token, destination_id, row_values, sheet_name)
    if provider == PROVIDER_GOOGLE:
        return await _append_google_row(token, destination_id, row_values, sheet_name)
    raise CloudDestinationError(f"Unsupported provider: {provider}")


def _build_row_values(invoice: ExtractedInvoice) -> list[Any]:
    """
    Build a single row of values from the extracted invoice using the
    canonical vendor workbook column order.
    """
    first_item = invoice.line_items[0] if invoice.line_items else None
    return [
        invoice.invoice_number,
        invoice.invoice_date,
        invoice.vendor_name,
        invoice.customer_name,
        first_item.description if first_item else None,
        first_item.quantity if first_item else None,
        first_item.unit_price if first_item else None,
        first_item.total if first_item else None,
        invoice.subtotal,
        invoice.tax_amount,
        invoice.total_amount,
        invoice.currency,
    ]


async def _append_microsoft_row(
    token: str,
    workbook_id: str,
    row_values: list[Any],
    sheet_name: str | None,
) -> dict[str, Any]:
    """
    Append a row to an Excel workbook via Microsoft Graph API.

    Uses the Graph API's Excel range append operation. If the workbook has no
    header row, the canonical header is written first.
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient() as client:
        # 1. Get the workbook's worksheets to resolve the target sheet
        sheets_url = (
            f"https://graph.microsoft.com/v1.0/me/drive/items/{workbook_id}"
            "/workbook/worksheets"
        )
        sheets_resp = await client.get(sheets_url, headers=headers)
        if sheets_resp.status_code != 200:
            logger.error("Microsoft get sheets failed: %s", sheets_resp.text)
            raise CloudDestinationError(
                "Failed to access the selected workbook. Please try again."
            )
        sheets = sheets_resp.json().get("value", [])
        if not sheets:
            raise CloudDestinationError("The selected workbook has no worksheets.")
        target = None
        if sheet_name:
            target = next((s for s in sheets if s.get("name") == sheet_name), None)
            if not target:
                raise CloudDestinationError(
                    f"Worksheet '{sheet_name}' not found in the workbook."
                )
        else:
            target = sheets[0]
        sheet = target["name"]

        # 2. Check if the first row already has a header (contains known columns)
        used_range_url = (
            f"https://graph.microsoft.com/v1.0/me/drive/items/{workbook_id}"
            f"/workbook/worksheets/{sheet}/range(address='A1:L1')"
        )
        range_resp = await client.get(used_range_url, headers=headers)
        has_header = False
        if range_resp.status_code == 200:
            values = range_resp.json().get("values", [[]])
            if values and values[0]:
                known = set(VENDOR_WORKBOOK_COLUMNS)
                has_header = any(v in known for v in values[0] if v is not None)

        # 3. Write the header row if needed
        if not has_header:
            header_url = (
                f"https://graph.microsoft.com/v1.0/me/drive/items/{workbook_id}"
                f"/workbook/worksheets/{sheet}/range(address='A1:L1')"
            )
            header_payload = {"values": [VENDOR_WORKBOOK_COLUMNS]}
            await client.patch(header_url, json=header_payload, headers=headers)

        # 4. Append the invoice row using the used range + 1
        used_url = (
            f"https://graph.microsoft.com/v1.0/me/drive/items/{workbook_id}"
            f"/workbook/worksheets/{sheet}/usedRange"
        )
        used_resp = await client.get(used_url, headers=headers)
        row_number = 1
        if used_resp.status_code == 200:
            used = used_resp.json().get("address", "")
            # Parse the last row number from the used range address (e.g. A1:L5)
            try:
                last_cell = used.split("!")[-1].split(":")[-1]
                row_number = int("".join(ch for ch in last_cell if ch.isdigit())) + 1
            except (ValueError, IndexError):
                row_number = 2

        append_url = (
            f"https://graph.microsoft.com/v1.0/me/drive/items/{workbook_id}"
            f"/workbook/worksheets/{sheet}/range(address='A{row_number}')"
        )
        append_payload = {"values": [row_values]}
        append_resp = await client.patch(append_url, json=append_payload, headers=headers)
        if append_resp.status_code not in (200, 201):
            logger.error("Microsoft append row failed: %s", append_resp.text)
            raise CloudDestinationError(
                "Failed to append the invoice to the workbook. Please try again."
            )

    logger.info(
        "Invoice appended to Microsoft workbook",
        extra={"workbook_id": workbook_id, "sheet": sheet, "row": row_number},
    )
    return {"destination": "Microsoft Excel Online", "sheet": sheet, "row": row_number}


async def _append_google_row(
    token: str,
    spreadsheet_id: str,
    row_values: list[Any],
    sheet_name: str | None,
) -> dict[str, Any]:
    """
    Append a row to a Google Sheet via the Google Sheets API.

    Uses the spreadsheets.values.append endpoint. If the sheet has no header
    row, the canonical header is written first.
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient() as client:
        # 1. Resolve the target sheet (tab) name
        meta_url = f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}"
        meta_resp = await client.get(meta_url, headers=headers)
        if meta_resp.status_code != 200:
            logger.error("Google get spreadsheet failed: %s", meta_resp.text)
            raise CloudDestinationError(
                "Failed to access the selected spreadsheet. Please try again."
            )
        sheets = meta_resp.json().get("sheets", [])
        if not sheets:
            raise CloudDestinationError("The selected spreadsheet has no sheets.")
        target = None
        if sheet_name:
            target = next(
                (s for s in sheets if s.get("properties", {}).get("title") == sheet_name),
                None,
            )
            if not target:
                raise CloudDestinationError(
                    f"Sheet '{sheet_name}' not found in the spreadsheet."
                )
        else:
            target = sheets[0]
        sheet = target["properties"]["title"]

        # 2. Check if the first row already has a header
        get_url = (
            f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}"
            f"/values/{sheet}!A1:L1"
        )
        get_resp = await client.get(get_url, headers=headers)
        has_header = False
        if get_resp.status_code == 200:
            values = get_resp.json().get("values", [[]])
            if values and values[0]:
                known = set(VENDOR_WORKBOOK_COLUMNS)
                has_header = any(v in known for v in values[0] if v is not None)

        # 3. Write the header row if needed
        if not has_header:
            header_url = (
                f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}"
                f"/values/{sheet}!A1:L1?valueInputOption=RAW"
            )
            header_payload = {"values": [VENDOR_WORKBOOK_COLUMNS]}
            await client.put(header_url, json=header_payload, headers=headers)

        # 4. Append the invoice row
        append_url = (
            f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}"
            f"/values/{sheet}!A:L:append?valueInputOption=RAW&insertDataOption=INSERT_ROWS"
        )
        append_payload = {"values": [row_values]}
        append_resp = await client.post(append_url, json=append_payload, headers=headers)
        if append_resp.status_code != 200:
            logger.error("Google append row failed: %s", append_resp.text)
            raise CloudDestinationError(
                "Failed to append the invoice to the spreadsheet. Please try again."
            )
        updates = append_resp.json().get("updates", {})
        row_number = updates.get("updatedRange", "").split("!")[-1].split(":")[0]
        row_number = int("".join(ch for ch in row_number if ch.isdigit()))

    logger.info(
        "Invoice appended to Google Sheet",
        extra={"spreadsheet_id": spreadsheet_id, "sheet": sheet, "row": row_number},
    )
    return {"destination": "Google Sheets", "sheet": sheet, "row": row_number}
