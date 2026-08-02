"""
Workbook Service

Handles appending extracted invoice data to an existing Excel workbook
(the "Vendor Workbook" feature).

This service is the foundation for the "Where should this invoice be saved?"
workflow. It currently supports appending to a local .xlsx file, Microsoft Excel Online,
and Google Sheets.


Features:
- Append a single invoice row to an existing workbook
- Auto-detect the target worksheet (first sheet by default, or a named sheet)
- Create a header row if the worksheet is empty
- Preserve existing workbook content and formatting
- Return the updated workbook as bytes for download
"""

import logging
from io import BytesIO
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet


from app.services.extraction_service import ExtractedInvoice

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Vendor Workbook Column Schema
# ---------------------------------------------------------------------------
# This defines the canonical column order for a "vendor workbook" row.
# It is intentionally aligned with common accounting/AP workflows so that
# the same row can later be pushed to Microsoft Excel Online or Google Sheets.
# ---------------------------------------------------------------------------


VENDOR_WORKBOOK_COLUMNS: list[str] = [
    "Invoice Number",
    "Invoice Date",
    "Vendor Name",
    "Customer Name",
    "Description",
    "Quantity",
    "Unit Price",
    "Line Total",
    "Subtotal",
    "Tax",
    "Total Amount",
    "Currency",
]

# Header styling for newly created workbooks
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")


class WorkbookAppendError(Exception):
    """Raised when appending data to a workbook fails."""


class WorkbookService:
    """
    Service for appending extracted invoice data to an existing Excel workbook.

    The service is stateless and operates entirely in memory. The uploaded
    workbook is loaded, a new row is appended, and the updated workbook is
    returned as bytes. No file is ever written to disk.
    """

    def append_invoice(
        self,
        workbook_bytes: bytes,
        invoice: ExtractedInvoice,
        sheet_name: str | None = None,
    ) -> bytes:
        """
        Append an extracted invoice as a new row in the given workbook.

        Args:
            workbook_bytes: The raw bytes of the existing .xlsx workbook.
            invoice: The structured invoice data to append.
            sheet_name: Optional name of the worksheet to append to.
                Defaults to the first (active) worksheet.

        Returns:
            The updated workbook as bytes, ready for download.

        Raises:
            WorkbookAppendError: If the workbook cannot be parsed or the
                target worksheet cannot be found.
        """
        try:
            wb = load_workbook(BytesIO(workbook_bytes))
        except Exception as exc:  # noqa: BLE001 - surface any parse error
            logger.warning("Failed to load workbook: %s", exc)
            raise WorkbookAppendError(
                "The uploaded file is not a valid Excel workbook (.xlsx)."
            ) from exc

        # Determine the target worksheet
        ws = self._resolve_worksheet(wb, sheet_name)

        # Find the header row (or create one if the sheet is empty)
        header_row = self._find_or_create_header(ws)

        # Build the row values from the invoice
        row_values = self._build_row_values(invoice)

        # Append the row at the first empty row below the header
        next_row = header_row + 1
        while ws.cell(row=next_row, column=1).value is not None:
            next_row += 1

        for col_idx, value in enumerate(row_values, start=1):
            ws.cell(row=next_row, column=col_idx, value=value)

        # Auto-size columns for readability (best-effort)
        self._autosize_columns(ws, header_row, next_row)

        # Save to bytes
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        logger.info(
            "Invoice appended to workbook",
            extra={
                "sheet": ws.title,
                "row": next_row,
                "invoice_number": invoice.invoice_number,
            },
        )

        return output.getvalue()

    # ------------------------------------------------------------------
    # Helper Methods
    # ------------------------------------------------------------------

    def _resolve_worksheet(self, wb: Workbook, sheet_name: str | None) -> Worksheet:
        """Resolve the target worksheet by name, or default to the active one."""
        if sheet_name:
            if sheet_name not in wb.sheetnames:
                raise WorkbookAppendError(
                    f"Worksheet '{sheet_name}' not found in the workbook. "
                    f"Available sheets: {', '.join(wb.sheetnames)}"
                )
            return wb[sheet_name]
        active = wb.active
        if active is None:
            raise WorkbookAppendError("The workbook has no active worksheet.")
        return active

    def _find_or_create_header(self, ws: Worksheet) -> int:

        """
        Find the header row in the worksheet, or create one if empty.

        Returns the row index of the header row.
        """
        # Check if the first row looks like a header (contains our known columns)
        first_row_values = [
            ws.cell(row=1, column=col).value for col in range(1, len(VENDOR_WORKBOOK_COLUMNS) + 1)
        ]
        known_columns = set(VENDOR_WORKBOOK_COLUMNS)
        if any(v in known_columns for v in first_row_values if v is not None):
            return 1

        # Otherwise, create a header row at row 1
        for col_idx, column_name in enumerate(VENDOR_WORKBOOK_COLUMNS, start=1):
            cell = ws.cell(row=1, column=col_idx, value=column_name)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL

        return 1

    def _build_row_values(self, invoice: ExtractedInvoice) -> list[Any]:
        """
        Build a single row of values from the extracted invoice.

        If the invoice has multiple line items, the first line item is used
        for the line-item columns and the invoice totals are preserved.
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

    def _autosize_columns(self, ws, header_row: int, data_row: int) -> None:
        """Best-effort column width adjustment based on content length."""
        for col_idx in range(1, len(VENDOR_WORKBOOK_COLUMNS) + 1):
            max_len = 0
            for row in range(header_row, data_row + 1):
                value = ws.cell(row=row, column=col_idx).value
                if value is not None:
                    max_len = max(max_len, len(str(value)))
            # Cap width between 10 and 40 characters
            width = min(max(max_len + 2, 10), 40)
            ws.column_dimensions[get_column_letter(col_idx)].width = width
