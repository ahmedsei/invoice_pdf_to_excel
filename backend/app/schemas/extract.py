"""
Extract API Schemas

Pydantic models for the PDF extraction and export endpoints.
"""

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------


class ExtractRequest(BaseModel):
    """Request to extract data from an uploaded PDF invoice."""

    email: str = Field(
        ...,
        description="User email for identification and usage tracking",
        examples=["user@example.com"],
    )


# ---------------------------------------------------------------------------
# Response Schemas
# ---------------------------------------------------------------------------


class LineItemSchema(BaseModel):
    """A single line item from an invoice."""

    description: str = Field(..., description="Item description")
    quantity: float | None = Field(None, description="Item quantity")
    unit_price: float | None = Field(None, description="Price per unit")
    total: float | None = Field(None, description="Line item total")
    confidence: float = Field(1.0, description="Extraction confidence score (0-1)")


class ExtractedDataSchema(BaseModel):
    """Structured data extracted from an invoice."""

    invoice_number: str | None = Field(None, description="Invoice number")
    invoice_date: str | None = Field(None, description="Invoice date (YYYY-MM-DD)")
    vendor_name: str | None = Field(None, description="Vendor/supplier name")
    customer_name: str | None = Field(None, description="Customer/client name")
    line_items: list[LineItemSchema] = Field(
        default_factory=list, description="Line items"
    )
    subtotal: float | None = Field(None, description="Subtotal amount")
    tax_amount: float | None = Field(None, description="Tax amount")
    total_amount: float | None = Field(None, description="Total amount")
    currency: str = Field("USD", description="Invoice currency")
    confidence_scores: dict[str, float] = Field(
        default_factory=dict, description="Confidence per field (0-1)"
    )
    missing_fields: list[str] = Field(
        default_factory=list, description="Fields that could not be extracted"
    )


class ExtractResponse(BaseModel):
    """Response from a successful extraction."""

    success: bool = Field(True, description="Whether extraction succeeded")
    job_id: str = Field(..., description="Unique job ID for tracking")
    data: ExtractedDataSchema = Field(..., description="Extracted invoice data")
    processing_time_ms: int = Field(
        ..., description="Processing time in milliseconds"
    )


class ExportRequest(BaseModel):
    """Request to generate an Excel file from a previous extraction."""

    job_id: str = Field(..., description="Job ID from a successful extraction")


class ExportResponse(BaseModel):
    """Response containing the download URL for the generated Excel file."""

    success: bool = Field(True, description="Whether export succeeded")
    download_url: str = Field(
        ..., description="URL to download the generated Excel file"
    )
    filename: str = Field(..., description="Suggested filename for the download")


class WorkbookAppendRequest(BaseModel):
    """
    Request to append extracted invoice data to an existing Excel workbook.

    The workbook file itself is uploaded as multipart form data alongside
    this JSON body. The job_id references the extraction job whose data
    should be appended.
    """

    job_id: str = Field(..., description="Job ID from a successful extraction")
    sheet_name: str | None = Field(
        None,
        description="Optional worksheet name to append to. Defaults to the active sheet.",
    )


class WorkbookAppendResponse(BaseModel):
    """Response after appending invoice data to a workbook."""

    success: bool = Field(True, description="Whether the append succeeded")
    download_url: str = Field(
        ..., description="URL to download the updated workbook"
    )
    filename: str = Field(..., description="Suggested filename for the download")
    sheet_name: str = Field(..., description="Worksheet the row was appended to")
    row_number: int = Field(..., description="Row number the invoice was appended to")


