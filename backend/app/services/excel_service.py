"""
Excel Service

Converts extracted invoice data into formatted Excel files.

Features:
- Convert extracted data to pandas DataFrame
- Generate Excel file entirely in memory (no temp files)
- Professional formatting (headers, columns, styling)
- Return file for download as bytes
"""

import logging
from io import BytesIO

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.services.extraction_service import ExtractedInvoice, LineItem

logger = logging.getLogger(__name__)

# Color scheme
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
DATA_FONT = Font(name="Calibri", size=11)
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1F4E79")
SECTION_FONT = Font(name="Calibri", size=11, bold=True, color="4472C4")
THIN_BORDER = Border(
    left=Side(style="thin", color="D9D9D9"),
    right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"),
    bottom=Side(style="thin", color="D9D9D9"),
)


class ExcelService:
    """
    Service for generating formatted Excel files from extracted invoice data.

    All processing is done in memory. The generated file is returned as bytes
    and never written to disk.
    """

    def generate(self, invoice: ExtractedInvoice) -> bytes:
        """
        Generate a formatted Excel file from extracted invoice data.

        Args:
            invoice: The structured invoice data to convert.

        Returns:
            Excel file as bytes, ready for download.
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "Invoice Data"

        # Set column widths
        ws.column_dimensions["A"].width = 20
        ws.column_dimensions["B"].width = 30
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 15
        ws.column_dimensions["E"].width = 15

        row = 1

        # ---- Title ----
        ws.merge_cells("A1:E1")
        ws["A1"] = "Invoice Extraction Report"
        ws["A1"].font = TITLE_FONT
        ws["A1"].alignment = Alignment(horizontal="center")
        row += 1

        # ---- Invoice Details Section ----
        row = self._write_section_header(ws, row, "Invoice Details")
        row = self._write_field(ws, row, "Invoice Number", invoice.invoice_number or "—")
        row = self._write_field(ws, row, "Invoice Date", invoice.invoice_date or "—")
        row = self._write_field(ws, row, "Vendor Name", invoice.vendor_name or "—")
        row = self._write_field(ws, row, "Customer Name", invoice.customer_name or "—")
        row = self._write_field(ws, row, "Currency", invoice.currency)
        row += 1

        # ---- Line Items Section ----
        if invoice.line_items:
            row = self._write_section_header(ws, row, "Line Items")
            row = self._write_line_items_table(ws, row, invoice.line_items)
            row += 1

        # ---- Totals Section ----
        row = self._write_section_header(ws, row, "Totals")
        if invoice.subtotal is not None:
            row = self._write_field(ws, row, "Subtotal", f"${invoice.subtotal:.2f}")
        if invoice.tax_amount is not None:
            row = self._write_field(ws, row, "Tax", f"${invoice.tax_amount:.2f}")
        if invoice.total_amount is not None:
            row = self._write_field(ws, row, "Total Amount", f"${invoice.total_amount:.2f}")
        row += 1

        # ---- Confidence Scores Section ----
        if invoice.confidence_scores:
            row = self._write_section_header(ws, row, "Extraction Confidence")
            for field, score in invoice.confidence_scores.items():
                label = field.replace("_", " ").title()
                score_pct = f"{score * 100:.0f}%"
                row = self._write_field(ws, row, label, score_pct)
            row += 1

        # ---- Missing Fields Section ----
        if invoice.missing_fields:
            row = self._write_section_header(ws, row, "Missing Fields")
            for field in invoice.missing_fields:
                row = self._write_field(ws, row, field.replace("_", " ").title(), "⚠ Not found")
            row += 1

        # Save to bytes
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        logger.debug(
            "Excel file generated",
            extra={
                "has_line_items": len(invoice.line_items) > 0,
                "has_total": invoice.total_amount is not None,
                "missing_fields": len(invoice.missing_fields),
            },
        )

        return output.getvalue()

    # ------------------------------------------------------------------
    # Helper Methods
    # ------------------------------------------------------------------

    def _write_section_header(self, ws, row: int, title: str) -> int:
        """Write a section header row and return the next row number."""
        ws.merge_cells(f"A{row}:E{row}")
        cell = ws.cell(row=row, column=1, value=title)
        cell.font = SECTION_FONT
        cell.alignment = Alignment(horizontal="left")
        row += 1
        return row

    def _write_field(self, ws, row: int, label: str, value: str) -> int:
        """Write a label-value pair and return the next row number."""
        label_cell = ws.cell(row=row, column=1, value=label)
        label_cell.font = Font(name="Calibri", size=11, bold=True)
        label_cell.alignment = Alignment(horizontal="right")
        label_cell.border = THIN_BORDER

        value_cell = ws.cell(row=row, column=2, value=value)
        value_cell.font = DATA_FONT
        value_cell.border = THIN_BORDER

        return row + 1

    def _write_line_items_table(self, ws, start_row: int, items: list[LineItem]) -> int:
        """Write line items as a formatted table and return the next row number."""
        row = start_row

        # Table headers
        headers = ["Description", "Quantity", "Unit Price", "Total"]
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=col_idx, value=header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER
        row += 1

        # Table data
        for item in items:
            ws.cell(row=row, column=1, value=item.description).font = DATA_FONT
            ws.cell(row=row, column=1).border = THIN_BORDER

            if item.quantity is not None:
                qty_cell = ws.cell(row=row, column=2, value=item.quantity)
                qty_cell.font = DATA_FONT
                qty_cell.alignment = Alignment(horizontal="center")
                qty_cell.border = THIN_BORDER

            if item.unit_price is not None:
                price_cell = ws.cell(row=row, column=3, value=item.unit_price)
                price_cell.font = DATA_FONT
                price_cell.number_format = "$#,##0.00"
                price_cell.alignment = Alignment(horizontal="right")
                price_cell.border = THIN_BORDER

            if item.total is not None:
                total_cell = ws.cell(row=row, column=4, value=item.total)
                total_cell.font = DATA_FONT
                total_cell.number_format = "$#,##0.00"
                total_cell.alignment = Alignment(horizontal="right")
                total_cell.border = THIN_BORDER

            row += 1

        return row
