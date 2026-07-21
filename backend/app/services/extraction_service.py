"""
Extraction Service

Parses raw invoice text (from digital PDF or OCR) into structured data.

Extracts:
- Invoice number
- Invoice date
- Vendor name
- Customer information
- Line items (description, quantity, unit price, total)
- Tax amount
- Total amount
- Confidence scoring for each field
- Missing field detection
"""

import logging
import re
from datetime import date, datetime
from dataclasses import dataclass, field, asdict

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data Classes
# ---------------------------------------------------------------------------


@dataclass
class LineItem:
    """A single line item from an invoice."""
    description: str
    quantity: float | None = None
    unit_price: float | None = None
    total: float | None = None
    confidence: float = 1.0


@dataclass
class ExtractedInvoice:
    """Structured data extracted from an invoice."""
    invoice_number: str | None = None
    invoice_date: str | None = None
    vendor_name: str | None = None
    customer_name: str | None = None
    line_items: list[LineItem] = field(default_factory=list)
    subtotal: float | None = None
    tax_amount: float | None = None
    total_amount: float | None = None
    currency: str = "USD"
    confidence_scores: dict[str, float] = field(default_factory=dict)
    missing_fields: list[str] = field(default_factory=list)
    raw_text: str = ""

    def to_dict(self) -> dict:
        """Convert to a JSON-serializable dictionary."""
        result = asdict(self)
        result["line_items"] = [asdict(item) for item in self.line_items]
        return result


# ---------------------------------------------------------------------------
# Extraction Patterns
# ---------------------------------------------------------------------------

# Invoice number patterns
INVOICE_NUM_PATTERNS = [
    re.compile(r"(?:invoice\s*(?:#|no|number|num|nr)[:\s]*)([a-z0-9][-a-z0-9/]+)", re.IGNORECASE),
    re.compile(r"(?:inv[:\s]*)([a-z0-9][-a-z0-9/]+)", re.IGNORECASE),
    re.compile(r"(?:bill\s*(?:#|no|number)[:\s]*)([a-z0-9][-a-z0-9/]+)", re.IGNORECASE),
]

# Date patterns (various formats)
DATE_PATTERNS = [
    # 01/15/2024, 01-15-2024
    re.compile(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})"),
    # 2024-01-15 (ISO)
    re.compile(r"(\d{4})-(\d{1,2})-(\d{1,2})"),
    # January 15, 2024 or Jan 15, 2024
    re.compile(r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+(\d{1,2}),?\s+(\d{4})", re.IGNORECASE),
    # 15 January 2024 or 15 Jan 2024
    re.compile(r"(\d{1,2})\s+(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?),?\s+(\d{4})", re.IGNORECASE),
]

# Date label patterns (to find which date is the invoice date)
INVOICE_DATE_LABELS = [
    re.compile(r"(?:invoice\s*date|date\s*of\s*invoice|inv\s*date)[:\s]*", re.IGNORECASE),
]

# Vendor name patterns
VENDOR_NAME_LABELS = [
    re.compile(r"(?:vendor|supplier|seller|from|bill\s*from)[:\s]*(.+)", re.IGNORECASE),
]

# Customer name patterns
CUSTOMER_NAME_LABELS = [
    re.compile(r"(?:customer|client|bill\s*to|ship\s*to|sold\s*to)[:\s]*(.+)", re.IGNORECASE),
]

# Total amount patterns
TOTAL_PATTERNS = [
    re.compile(r"(?:total\s*(?:due|amount|cost|price)?[:\s]*)[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:amount\s*(?:due|payable)?[:\s]*)[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:grand\s*total)[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:balance\s*(?:due)?[:\s]*)[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]

# Subtotal patterns
SUBTOTAL_PATTERNS = [
    re.compile(r"(?:subtotal)[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]

# Tax patterns
TAX_PATTERNS = [
    re.compile(r"(?:tax|vat|gst|hst)[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:tax|vat|gst|hst)\s*(?:\([\d.]+%\))?[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]

# Line item patterns (description, quantity, unit price, total)
# This is a best-effort pattern for tabular data
LINE_ITEM_PATTERN = re.compile(
    r"^(.+?)\s+(\d+(?:\.\d+)?)\s+[\$€£]?\s*([\d,]+\.\d{2})\s+[\$€£]?\s*([\d,]+\.\d{2})\s*$",
    re.MULTILINE,
)


# ---------------------------------------------------------------------------
# Extraction Service
# ---------------------------------------------------------------------------


class ExtractionService:
    """
    Service for extracting structured invoice data from raw text.

    Uses regex patterns and heuristics to identify common invoice fields.
    Confidence scores are assigned based on pattern match quality.
    """

    def extract(self, raw_text: str) -> ExtractedInvoice:
        """
        Extract structured invoice data from raw text.

        Args:
            raw_text: The full text extracted from the PDF (digital or OCR).

        Returns:
            An ExtractedInvoice dataclass with all found fields.
        """
        invoice = ExtractedInvoice(raw_text=raw_text)

        if not raw_text or not raw_text.strip():
            invoice.missing_fields = self._get_all_field_names()
            return invoice

        lines = raw_text.split("\n")

        # Extract each field
        invoice.invoice_number = self._extract_invoice_number(raw_text)
        invoice.invoice_date = self._extract_invoice_date(raw_text, lines)
        invoice.vendor_name = self._extract_vendor_name(lines)
        invoice.customer_name = self._extract_customer_name(lines)
        invoice.line_items = self._extract_line_items(raw_text)
        invoice.subtotal = self._extract_amount(raw_text, SUBTOTAL_PATTERNS)
        invoice.tax_amount = self._extract_amount(raw_text, TAX_PATTERNS)
        invoice.total_amount = self._extract_amount(raw_text, TOTAL_PATTERNS)

        # Calculate confidence scores
        invoice.confidence_scores = self._calculate_confidence(invoice)

        # Detect missing fields
        invoice.missing_fields = self._detect_missing_fields(invoice)

        return invoice

    # ------------------------------------------------------------------
    # Field Extraction Methods
    # ------------------------------------------------------------------

    def _extract_invoice_number(self, text: str) -> str | None:
        """Extract invoice number using regex patterns."""
        for pattern in INVOICE_NUM_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(1).strip()
        return None

    def _extract_invoice_date(self, text: str, lines: list[str]) -> str | None:
        """
        Extract invoice date.

        First looks for date labels like "Invoice Date:", then falls back
        to finding any date in the text.
        """
        # First, try to find a date near an invoice date label
        for i, line in enumerate(lines):
            for label_pattern in INVOICE_DATE_LABELS:
                if label_pattern.search(line):
                    # Check this line and the next few lines for a date
                    for j in range(i, min(i + 3, len(lines))):
                        date_str = self._find_date_in_text(lines[j])
                        if date_str:
                            return date_str

        # Fallback: find the first date in the text
        for line in lines:
            date_str = self._find_date_in_text(line)
            if date_str:
                return date_str

        return None

    def _find_date_in_text(self, text: str) -> str | None:
        """Find a date string in text using various patterns."""
        for pattern in DATE_PATTERNS:
            match = pattern.search(text)
            if match:
                groups = match.groups()
                try:
                    if len(groups) == 3:
                        if pattern == DATE_PATTERNS[0]:  # MM/DD/YYYY or DD/MM/YYYY
                            # Try to parse as MM/DD/YYYY first
                            m, d, y = groups
                            parsed = datetime.strptime(f"{m}/{d}/{y}", "%m/%d/%Y")
                            return parsed.strftime("%Y-%m-%d")
                        elif pattern == DATE_PATTERNS[1]:  # YYYY-MM-DD
                            y, m, d = groups
                            parsed = datetime.strptime(f"{y}-{m}-{d}", "%Y-%m-%d")
                            return parsed.strftime("%Y-%m-%d")
                        elif pattern in (DATE_PATTERNS[2], DATE_PATTERNS[3]):  # Named months
                            # Parse named month formats
                            from dateutil import parser
                            parsed = parser.parse(match.group(0), fuzzy=True)
                            return parsed.strftime("%Y-%m-%d")
                except (ValueError, ImportError):
                    continue
        return None

    def _extract_vendor_name(self, lines: list[str]) -> str | None:
        """Extract vendor/supplier name."""
        for i, line in enumerate(lines):
            for pattern in VENDOR_NAME_LABELS:
                match = pattern.search(line)
                if match:
                    name = match.group(1).strip()
                    # Clean up common artifacts
                    name = name.strip(":,- \t")
                    if name:
                        return name
        return None

    def _extract_customer_name(self, lines: list[str]) -> str | None:
        """Extract customer/client name."""
        for i, line in enumerate(lines):
            for pattern in CUSTOMER_NAME_LABELS:
                match = pattern.search(line)
                if match:
                    name = match.group(1).strip()
                    name = name.strip(":,- \t")
                    if name:
                        return name
        return None

    def _extract_line_items(self, text: str) -> list[LineItem]:
        """Extract line items from tabular data."""
        items: list[LineItem] = []
        for match in LINE_ITEM_PATTERN.finditer(text):
            description = match.group(1).strip()
            try:
                quantity = float(match.group(2))
                unit_price = float(match.group(3).replace(",", ""))
                total = float(match.group(4).replace(",", ""))
                items.append(
                    LineItem(
                        description=description,
                        quantity=quantity,
                        unit_price=unit_price,
                        total=total,
                    )
                )
            except ValueError:
                continue

        return items

    def _extract_amount(self, text: str, patterns: list[re.Pattern]) -> float | None:
        """Extract a monetary amount using a list of patterns."""
        for pattern in patterns:
            match = pattern.search(text)
            if match:
                try:
                    return float(match.group(1).replace(",", ""))
                except ValueError:
                    continue
        return None

    # ------------------------------------------------------------------
    # Confidence & Validation
    # ------------------------------------------------------------------

    def _calculate_confidence(self, invoice: ExtractedInvoice) -> dict[str, float]:
        """
        Calculate confidence scores for each extracted field.

        Returns a dict mapping field names to confidence values (0.0 to 1.0).
        """
        scores: dict[str, float] = {}

        # Invoice number confidence
        if invoice.invoice_number:
            # Higher confidence for alphanumeric with standard format
            if re.match(r"^[A-Za-z0-9][-A-Za-z0-9/]+$", invoice.invoice_number):
                scores["invoice_number"] = 0.9
            else:
                scores["invoice_number"] = 0.6
        else:
            scores["invoice_number"] = 0.0

        # Date confidence
        if invoice.invoice_date:
            try:
                datetime.strptime(invoice.invoice_date, "%Y-%m-%d")
                scores["invoice_date"] = 0.95
            except ValueError:
                scores["invoice_date"] = 0.5
        else:
            scores["invoice_date"] = 0.0

        # Vendor name confidence
        if invoice.vendor_name:
            # Higher confidence if it looks like a company name
            if len(invoice.vendor_name) > 3:
                scores["vendor_name"] = 0.8
            else:
                scores["vendor_name"] = 0.5
        else:
            scores["vendor_name"] = 0.0

        # Customer name confidence
        if invoice.customer_name:
            scores["customer_name"] = 0.8 if len(invoice.customer_name) > 3 else 0.5
        else:
            scores["customer_name"] = 0.0

        # Line items confidence
        if invoice.line_items:
            scores["line_items"] = min(1.0, len(invoice.line_items) * 0.2)
        else:
            scores["line_items"] = 0.0

        # Total amount confidence
        if invoice.total_amount is not None:
            scores["total_amount"] = 0.9
        else:
            scores["total_amount"] = 0.0

        # Tax confidence
        if invoice.tax_amount is not None:
            scores["tax_amount"] = 0.85
        else:
            scores["tax_amount"] = 0.0

        return scores

    def _detect_missing_fields(self, invoice: ExtractedInvoice) -> list[str]:
        """Identify which fields could not be extracted."""
        missing: list[str] = []

        if not invoice.invoice_number:
            missing.append("invoice_number")
        if not invoice.invoice_date:
            missing.append("invoice_date")
        if not invoice.vendor_name:
            missing.append("vendor_name")
        if not invoice.customer_name:
            missing.append("customer_name")
        if not invoice.line_items:
            missing.append("line_items")
        if invoice.total_amount is None:
            missing.append("total_amount")
        if invoice.tax_amount is None:
            missing.append("tax_amount")

        return missing

    def _get_all_field_names(self) -> list[str]:
        """Return all possible field names (for empty invoices)."""
        return [
            "invoice_number",
            "invoice_date",
            "vendor_name",
            "customer_name",
            "line_items",
            "total_amount",
            "tax_amount",
        ]
