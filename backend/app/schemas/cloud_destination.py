"""
Cloud Destination API Schemas

Pydantic models for the Microsoft Excel Online and Google Sheets
destination endpoints (the "Where should this invoice be saved?" workflow).
"""

from typing import Any

from pydantic import BaseModel, Field


class AuthUrlRequest(BaseModel):
    """Request to generate an OAuth authorization URL for a provider."""

    email: str = Field(..., description="User email to correlate the callback")


class AuthUrlResponse(BaseModel):
    """Response containing the OAuth authorization URL."""

    auth_url: str = Field(..., description="URL the user should be redirected to")


class ConnectionStatusResponse(BaseModel):
    """Response indicating whether a provider account is connected."""

    provider: str = Field(..., description="Provider name (microsoft or google)")
    connected: bool = Field(..., description="Whether the account is connected")
    email: str = Field(..., description="User email")
    account_email: str | None = Field(
        None, description="Email of the connected account (if connected)"
    )
    account_name: str | None = Field(
        None, description="Display name of the connected account (if known)"
    )



class DestinationItem(BaseModel):
    """A single available workbook (Microsoft) or spreadsheet (Google)."""

    id: str = Field(..., description="Provider-specific file ID")
    name: str = Field(..., description="File name")
    type: str = Field(..., description="workbook or spreadsheet")
    web_url: str | None = Field(None, description="Link to open the file")


class ListDestinationsResponse(BaseModel):
    """Response listing available workbooks or spreadsheets."""

    provider: str = Field(..., description="Provider name")
    destinations: list[DestinationItem] = Field(
        default_factory=list, description="Available destinations"
    )


class AppendRequest(BaseModel):
    """Request to append an invoice row to a cloud destination."""

    job_id: str = Field(..., description="Job ID from a successful extraction")
    destination_id: str = Field(
        ..., description="Workbook (Microsoft) or spreadsheet (Google) ID"
    )
    sheet_name: str | None = Field(
        None, description="Optional worksheet/sheet name. Defaults to the first sheet."
    )


class AppendResponse(BaseModel):
    """Response after appending an invoice row to a cloud destination."""

    success: bool = Field(True, description="Whether the append succeeded")
    destination: str = Field(..., description="Destination name")
    sheet: str = Field(..., description="Sheet the row was appended to")
    row: int = Field(..., description="Row number the invoice was appended to")
    web_url: str | None = Field(None, description="Link to open the destination")
