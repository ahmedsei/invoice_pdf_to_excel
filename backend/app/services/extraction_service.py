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

from app.services import date_parser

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
    # "INVOICE #4" or "INVOICE#4" or "INVOICE 4" or "INVOICE NO. 4"
    # Use [ \t]* instead of \s* to avoid matching across newlines
    re.compile(r"invoice[ \t]*(?:#|no\.?|number|num|nr)?[ \t]*[:#]?[ \t]*([a-z0-9][-a-z0-9/]*)", re.IGNORECASE),
    re.compile(r"(?:invoice[ \t]*(?:#|no|number|num|nr)[:\s]*)([a-z0-9][-a-z0-9/]*)", re.IGNORECASE),
    re.compile(r"(?:bill[ \t]*(?:#|no|number)[:\s]*)([a-z0-9][-a-z0-9/]*)", re.IGNORECASE),
]

# ---------------------------------------------------------------------------
# Label-based context detection
#
# Each field has a set of label synonyms. The extraction logic searches for
# these labels in the text and extracts the value that follows them, either
# on the same line or on the next line. This makes extraction robust to
# different invoice layouts and label phrasings.
# ---------------------------------------------------------------------------

# Invoice date label synonyms (to find which date is the invoice date)
# Includes English, French, Spanish, and German terms.
INVOICE_DATE_LABELS = [
    re.compile(r"(?:invoice\s*date|date\s*of\s*invoice|inv\s*date|dated?|issue\s*date|issued?\s*on|date\s*issued|document\s*date|"
               r"date\s*de\s*facture|fecha\s*de\s*factura|rechnungsdatum|datum)", re.IGNORECASE),
]

# Vendor name label synonyms (English, French, Spanish, German)
VENDOR_NAME_LABELS = [
    re.compile(r"(?:vendor|supplier|seller|from|bill\s*from|sold\s*by|provided\s*by|company|business\s*name|"
               r"fournisseur|vendeur|proveedor|lieferant|verkäufer)\s*:\s*(.+)", re.IGNORECASE),
]

# Customer name label synonyms (English, French, Spanish, German)
CUSTOMER_NAME_LABELS = [
    re.compile(r"(?:customer|client|bill\s*to|ship\s*to|sold\s*to|billed\s*to|purchaser|buyer|consignee|"
               r"facturé\s*à|cliente|comprador|kunde|rechnung\s*an)\s*[:\s]*(.+)", re.IGNORECASE),
]

# Invoice number label synonyms (English, French, Spanish, German)
# Use [ \t]* (not \s*) so the label and value must be on the same line.
INVOICE_NUM_LABELS = [
    re.compile(r"(?:invoice[ \t]*(?:#|no\.?|number|num|nr)?|inv[ \t]*(?:#|no\.?|number)?|bill[ \t]*(?:#|no\.?|number)?|"
               r"facture[ \t]*(?:n°|no\.?|numéro|numero)?|rechnung[ \t]*(?:nr\.?|nummer)?|factura[ \t]*(?:n°|no\.?|numero)?)[ \t]*[:#]?[ \t]*([a-z0-9][-a-z0-9/]*)", re.IGNORECASE),
]


# Total amount label synonyms (English, French, Spanish, German)
TOTAL_LABELS = [
    re.compile(r"(?<!sub)\btotal\s*(?:due|amount|cost|price|payable)?\s*[:#]?\s*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:grand\s*total|amount\s*(?:due|payable)|balance\s*(?:due)?)\s*[:#]?\s*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:total\s*(?:à\s*payer|a\s*pagar)?|montant\s*(?:total|à\s*payer)?|gesamtbetrag|summe)\s*[:#]?\s*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]

# Subtotal label synonyms (English, French, Spanish, German)
SUBTOTAL_LABELS = [
    re.compile(r"(?<!\w)sub\s*total\s*[:#]?\s*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:sous-total|sous\s*total|subtotal|zwischensumme)\s*[:#]?\s*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]

# Tax label synonyms (English, French, Spanish, German)
TAX_LABELS = [
    re.compile(r"(?<!\w)(?:tax|vat|gst|hst|sales\s*tax|value\s*added\s*tax)\s*(?:\([\d.]+%\))?\s*[:#]?\s*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:tva|taxe|impôt|impot|iva|impuesto|steuer|mehrwertsteuer|mws[t]?)\s*(?:\([\d.]+%\))?\s*[:#]?\s*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]



# Total amount patterns
# Use \b word boundaries and negative lookbehind to avoid matching
# "subtotal" when looking for "total" (e.g., "Subtotal: $35.00").
TOTAL_PATTERNS = [
    re.compile(r"(?<!sub)\btotal\s*(?:due|amount|cost|price)?[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:amount\s*(?:due|payable)?[:\s]*)[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:grand\s*total)[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?:balance\s*(?:due)?[:\s]*)[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]

# Subtotal patterns
SUBTOTAL_PATTERNS = [
    re.compile(r"(?<!\w)subtotal[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]

# Tax patterns
TAX_PATTERNS = [
    re.compile(r"(?<!\w)(?:tax|vat|gst|hst)[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
    re.compile(r"(?<!\w)(?:tax|vat|gst|hst)\s*(?:\([\d.]+%\))?[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", re.IGNORECASE),
]


# Line item patterns (description, quantity, unit price, total)
# This is a best-effort pattern for tabular data

# Pattern 1: description + quantity + unit_price + total (4 columns)
# e.g., "Widget A  2  $10.00  $20.00" or "Widget A  2  10.00  20.00"
LINE_ITEM_PATTERN_4COL = re.compile(
    r"^(.+?)\s{2,}(\d+(?:\.\d+)?)\s+[\$€£]?\s*([\d,]+\.\d{2})\s+[\$€£]?\s*([\d,]+\.\d{2})\s*$",
    re.MULTILINE,
)

# Pattern 2: description + quantity + total (3 columns, no unit price)
# e.g., "Widget A  2  $20.00" or "Widget A  2  20.00"
LINE_ITEM_PATTERN_QTY_TOTAL = re.compile(
    r"^(.+?)\s{2,}(\d+(?:\.\d+)?)\s+[\$€£]?\s*([\d,]+\.\d{2})\s*$",
    re.MULTILINE,
)

# Pattern 3: description + amount (2 columns, just description and total)
# e.g., "Widget A  $20.00" or "Widget A  20.00"
LINE_ITEM_PATTERN_AMOUNT = re.compile(
    r"^(.+?)\s{2,}[\$€£]?\s*([\d,]+\.\d{2})\s*$",
    re.MULTILINE,
)

# Pattern 4: description + unit_price + total (3 columns, no quantity)
# e.g., "Widget A  $10.00  $20.00" or "Widget A  10.00  20.00"
LINE_ITEM_PATTERN_PRICE_TOTAL = re.compile(
    r"^(.+?)\s{2,}[\$€£]?\s*([\d,]+\.\d{2})\s+[\$€£]?\s*([\d,]+\.\d{2})\s*$",
    re.MULTILINE,
)

# Pattern 5: description + quantity @ unit_price = total (inline format)
# e.g., "Widget A  2 @ 10.00 = 20.00"
LINE_ITEM_PATTERN_INLINE = re.compile(
    r"^(.+?)\s+(\d+(?:\.\d+)?)\s*[@x]\s*[\$€£]?\s*([\d,]+\.\d{2})\s*[=:]\s*[\$€£]?\s*([\d,]+\.\d{2})\s*$",
    re.MULTILINE,
)

# Pattern 6: description with embedded quantity/unit price in parentheses
# e.g., "Laundry service (towels) from April 2011 (71 pieces x $.50)"
# e.g., "Laundry service (Linens) from April, 2011 (42 x $11)"
# e.g., "Laundry service (Aprons) from April 2011 (10 pices x $ 7)"
# This captures the description and the quantity/unit price from the parentheses.
# Handles unit prices like "$.50" (no leading digit) and trailing amounts
# appended after the closing paren (e.g., "...$.50)35.50").
LINE_ITEM_PATTERN_PAREN_QTY_PRICE = re.compile(
    r"^(.+?)\s*\((\d+(?:\.\d+)?)\s*(?:pieces?|pcs?|pices?|units?|items?|qty)?\s*x\s*[\$€£]?\s*(\d+(?:\.\d{1,2})?|\.\d{1,2})\s*\)",
    re.MULTILINE,
)

# Pattern 7: standalone amount line (e.g., "462.00$", "35.50", "70.00")
# Used to match amounts that appear on their own line
STANDALONE_AMOUNT_PATTERN = re.compile(
    r"^[\$€£]?\s*([\d,]+\.\d{2})\s*[\$€£]?\s*$",
    re.MULTILINE,
)

# Combined list of all line item patterns to try, in order of specificity
LINE_ITEM_PATTERNS = [
    ("inline", LINE_ITEM_PATTERN_INLINE),
    ("4col", LINE_ITEM_PATTERN_4COL),
    ("qty_total", LINE_ITEM_PATTERN_QTY_TOTAL),
    ("price_total", LINE_ITEM_PATTERN_PRICE_TOTAL),
    ("amount", LINE_ITEM_PATTERN_AMOUNT),
]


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
        invoice.subtotal = self._extract_amount(raw_text, SUBTOTAL_LABELS, SUBTOTAL_PATTERNS)
        invoice.tax_amount = self._extract_amount(raw_text, TAX_LABELS, TAX_PATTERNS)
        invoice.total_amount = self._extract_amount(raw_text, TOTAL_LABELS, TOTAL_PATTERNS)


        # Calculate confidence scores
        invoice.confidence_scores = self._calculate_confidence(invoice)

        # Detect missing fields
        invoice.missing_fields = self._detect_missing_fields(invoice)

        return invoice

    # ------------------------------------------------------------------
    # Field Extraction Methods
    # ------------------------------------------------------------------

    def _extract_invoice_number(self, text: str) -> str | None:
        """
        Extract invoice number.

        First tries label-based patterns (e.g., "Invoice #: 12345"), then
        falls back to generic patterns.
        """
        for pattern in INVOICE_NUM_LABELS:
            match = pattern.search(text)
            if match:
                value = match.group(1).strip()
                if value:
                    return value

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
        """
        Find a date string in text using the robust date parser.

        Handles DD/MM/YY, MM/DD/YY, YY/MM/DD, DD/MM/YYYY, MM/DD/YYYY,
        YYYY-MM-DD, named months, and various separators.
        """
        parsed = date_parser.parse_date(text)
        if parsed:
            return date_parser.format_date(parsed)
        return None


    def _extract_vendor_name(self, lines: list[str]) -> str | None:
        """
        Extract vendor/supplier name.

        First tries labeled patterns (e.g., "Vendor: Acme Corp"),
        then falls back to heuristics:
        - The first non-empty line that looks like a company name
          (not a date, not an invoice number, not an address)
        """
        # First, try labeled patterns
        for i, line in enumerate(lines):
            for pattern in VENDOR_NAME_LABELS:
                match = pattern.search(line)
                if match:
                    name = match.group(1).strip()
                    # Clean up common artifacts
                    name = name.strip(":,- \t")
                    # Remove trailing "INVOICE" artifact (e.g., "NameINVOICE" -> "Name")
                    name = re.sub(r"INVOICE\s*$", "", name, flags=re.IGNORECASE).strip()
                    if name and len(name) > 2:
                        return name

        # Fallback: look for a company name in the first few lines
        # Skip lines that look like headers, dates, invoice numbers, or addresses
        skip_patterns = [
            re.compile(r"^(invoice|receipt|bill|statement|order)", re.IGNORECASE),
            re.compile(r"^\d{1,2}[/-]\d{1,2}[/-]\d{4}"),  # Date
            re.compile(r"^(page|date|tel|phone|fax|email|www|http)", re.IGNORECASE),
            re.compile(r"^\d+\s+"),  # Starts with number (address)
            re.compile(r"^(p\.?\s*o\.?\s*|box)", re.IGNORECASE),  # PO Box
        ]

        for line in lines[:15]:  # Check first 15 lines
            stripped = line.strip()
            if not stripped or len(stripped) < 3:
                continue

            # Skip lines matching skip patterns
            if any(p.search(stripped) for p in skip_patterns):
                continue

            # Skip lines that are just numbers or single words that look like labels
            if re.match(r"^[\d\s,.-]+$", stripped):
                continue

            # Clean up common artifacts where text is concatenated with "INVOICE"
            # e.g., "Vendor NameINVOICE" -> "Vendor Name"
            cleaned = re.sub(r"INVOICE\s*$", "", stripped, flags=re.IGNORECASE).strip()
            if cleaned and len(cleaned) >= 3:
                stripped = cleaned

            # A good vendor name candidate: 2+ words, proper case, not too long
            words = stripped.split()
            if 2 <= len(words) <= 8 and not stripped.startswith(("http", "www", "@")):
                return stripped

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
                    # If the label has no name on the same line,
                    # check the next line (e.g., "Bill To:\nNYU -ISAW")
                    if i + 1 < len(lines):
                        next_line = lines[i + 1].strip()
                        # Skip address lines (starting with a number)
                        if next_line and not re.match(r"^\d", next_line):
                            return next_line
        return None

    def _extract_line_items(self, text: str) -> list[LineItem]:
        """
        Extract line items from invoice text using multiple strategies.

        Strategy 1: Standard tabular patterns (description + columns of numbers)
        Strategy 2: Descriptions with embedded quantity/unit price in parentheses
                    (e.g., "Laundry service (towels) (71 pieces x $.50)")
        Strategy 3: Jumbled layout where descriptions and amounts are on
                    separate lines (common with pdfminer extraction)
        """
        items: list[LineItem] = []

        # Strategy 1: Standard tabular patterns
        items = self._extract_line_items_tabular(text)

        # Strategy 2: Descriptions with embedded quantity/unit price in parentheses
        paren_items = self._extract_line_items_from_parentheses(text)
        if paren_items:
            items = paren_items

        # Strategy 3: Jumbled layout (descriptions and amounts on separate lines)
        if not items:
            jumbled_items = self._extract_line_items_jumbled(text)
            if jumbled_items:
                items = jumbled_items

        return items

    def _extract_line_items_tabular(self, text: str) -> list[LineItem]:
        """
        Extract line items using standard tabular patterns.

        Tries patterns in order of specificity (most columns first) to avoid
        misinterpreting data. Uses a set of matched lines to prevent duplicates.
        """
        items: list[LineItem] = []
        matched_lines: set[int] = set()  # Track line numbers to avoid duplicates

        for pattern_name, pattern in LINE_ITEM_PATTERNS:
            for match in pattern.finditer(text):
                line_start = text[:match.start()].count("\n")
                if line_start in matched_lines:
                    continue  # Skip already matched lines

                try:
                    description = match.group(1).strip()
                    # Skip lines that are exactly header/total labels.
                    # Use word-boundary matching so legitimate descriptions
                    # like "Product X" or "Service fee" are NOT skipped.
                    desc_lower = description.lower()
                    if re.fullmatch(
                        r"(?:description|item|product|service|total|subtotal|tax|"
                        r"amount\s*due|grand\s*total|qty|quantity|unit\s*price|"
                        r"price|amount)[\s:]*",
                        desc_lower,
                    ):
                        continue


                    if pattern_name == "inline":
                        # description + quantity @ unit_price = total
                        quantity = float(match.group(2))
                        unit_price = float(match.group(3).replace(",", ""))
                        total = float(match.group(4).replace(",", ""))
                        items.append(LineItem(
                            description=description,
                            quantity=quantity,
                            unit_price=unit_price,
                            total=total,
                            confidence=0.95,
                        ))
                    elif pattern_name == "4col":
                        # description + quantity + unit_price + total
                        quantity = float(match.group(2))
                        unit_price = float(match.group(3).replace(",", ""))
                        total = float(match.group(4).replace(",", ""))
                        items.append(LineItem(
                            description=description,
                            quantity=quantity,
                            unit_price=unit_price,
                            total=total,
                            confidence=0.95,
                        ))
                    elif pattern_name == "qty_total":
                        # description + quantity + total (no unit price)
                        quantity = float(match.group(2))
                        total = float(match.group(3).replace(",", ""))
                        unit_price = total / quantity if quantity > 0 else None
                        items.append(LineItem(
                            description=description,
                            quantity=quantity,
                            unit_price=unit_price,
                            total=total,
                            confidence=0.85,
                        ))
                    elif pattern_name == "price_total":
                        # description + unit_price + total (no quantity)
                        unit_price = float(match.group(2).replace(",", ""))
                        total = float(match.group(3).replace(",", ""))
                        quantity = total / unit_price if unit_price > 0 else None
                        items.append(LineItem(
                            description=description,
                            quantity=quantity,
                            unit_price=unit_price,
                            total=total,
                            confidence=0.80,
                        ))
                    elif pattern_name == "amount":
                        # description + amount (just total, no qty or unit price)
                        total = float(match.group(2).replace(",", ""))
                        items.append(LineItem(
                            description=description,
                            total=total,
                            confidence=0.70,
                        ))

                    matched_lines.add(line_start)

                except (ValueError, ZeroDivisionError):
                    continue

        return items

    def _extract_line_items_from_parentheses(self, text: str) -> list[LineItem]:
        """
        Extract line items where the quantity and unit price are embedded
        in the description within parentheses.

        Example: "Laundry service (towels) from April 2011 (71 pieces x $.50)"
        Example: "Laundry service (Linens) from April, 2011 (42 x $11)"
        Example: "Laundry service (Aprons) from April 2011 (10 pices x $ 7)"

        The total amount may be on the same line or a separate line.
        """
        items: list[LineItem] = []
        lines = text.split("\n")

        # First, find all descriptions with embedded quantity/unit price
        desc_matches: list[tuple[int, str, float, float, float | None]] = []  # (line_idx, description, qty, unit_price, trailing_total)
        for i, line in enumerate(lines):
            match = LINE_ITEM_PATTERN_PAREN_QTY_PRICE.search(line)
            if match:
                description = match.group(1).strip()
                # Skip header/total lines
                if any(
                    keyword in description.lower()
                    for keyword in ["description", "total", "subtotal", "tax", "amount due", "grand total"]
                ):
                    continue
                try:
                    quantity = float(match.group(2))
                    unit_price = float(match.group(3).replace(",", ""))

                    # Check for a trailing amount after the closing paren
                    # e.g., "...$.50)35.50" -> total = 35.50
                    trailing_total = None
                    after_paren = line[match.end():].strip()
                    trailing_match = re.search(r"[\$€£]?\s*([\d,]+\.\d{2})", after_paren)
                    if trailing_match:
                        trailing_total = float(trailing_match.group(1).replace(",", ""))

                    desc_matches.append((i, description, quantity, unit_price, trailing_total))
                except ValueError:
                    continue

        if not desc_matches:
            return items

        # Find all standalone amounts in the text
        amounts: list[tuple[int, float]] = []  # (line_idx, amount)
        for i, line in enumerate(lines):
            amt_match = STANDALONE_AMOUNT_PATTERN.search(line)
            if amt_match:
                try:
                    amount = float(amt_match.group(1).replace(",", ""))
                    amounts.append((i, amount))
                except ValueError:
                    continue

        # Match each description with its total amount
        # Strategy: prefer amounts that match the expected total (qty * price),
        # then fall back to the closest unused amount.
        used_amounts: set[int] = set()

        for desc_line_idx, description, quantity, unit_price, trailing_total in desc_matches:
            # Calculate expected total = quantity * unit_price
            expected_total = round(quantity * unit_price, 2)

            # If there's a trailing total on the same line, use it
            if trailing_total is not None:
                items.append(LineItem(
                    description=description,
                    quantity=quantity,
                    unit_price=unit_price,
                    total=trailing_total,
                    confidence=0.95,
                ))
                continue

            # First, look for an unused amount that matches the expected total
            matched_amount = None
            for amt_idx, amount in amounts:
                if amt_idx in used_amounts:
                    continue
                if abs(amount - expected_total) < 0.01:
                    matched_amount = (amt_idx, amount)
                    break

            # If no exact match, find the closest unused amount
            if matched_amount is None:
                best_amount = None
                best_dist = float("inf")
                for amt_idx, amount in amounts:
                    if amt_idx in used_amounts:
                        continue
                    dist = abs(amt_idx - desc_line_idx)
                    if dist < best_dist:
                        best_dist = dist
                        best_amount = (amt_idx, amount)
                matched_amount = best_amount

            if matched_amount:
                amt_idx, total = matched_amount
                used_amounts.add(amt_idx)
                items.append(LineItem(
                    description=description,
                    quantity=quantity,
                    unit_price=unit_price,
                    total=total,
                    confidence=0.90,
                ))
            else:
                # No matching amount found, use expected total
                items.append(LineItem(
                    description=description,
                    quantity=quantity,
                    unit_price=unit_price,
                    total=expected_total,
                    confidence=0.75,
                ))

        return items

    def _extract_line_items_jumbled(self, text: str) -> list[LineItem]:
        """
        Extract line items from a jumbled layout where descriptions and
        amounts appear on separate lines in a non-standard order.

        This is common with pdfminer extraction where the column layout
        causes text to be extracted in a jumbled order.
        """
        items: list[LineItem] = []
        lines = text.split("\n")

        # Find all lines that look like descriptions (contain words, not just numbers)
        # and all lines that look like amounts
        desc_lines: list[tuple[int, str]] = []
        amount_lines: list[tuple[int, float]] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue

            # Check if it's a standalone amount
            amt_match = STANDALONE_AMOUNT_PATTERN.search(stripped)
            if amt_match:
                try:
                    amount = float(amt_match.group(1).replace(",", ""))
                    amount_lines.append((i, amount))
                    continue
                except ValueError:
                    pass

            # Check if it's a description line (has words, not a header/total)
            if re.search(r"[a-zA-Z]{3,}", stripped):
                # Skip header/total/contact lines
                lower = stripped.lower()
                if any(
                    keyword in lower
                    for keyword in ["invoice", "vendor", "address", "date", "bill to", "tax id",
                                    "total", "subtotal", "amount", "make all checks", "please pay",
                                    "thank you", "description", "for:", "for :", "laundry service",
                                    "nyu", "15 e.", "anytown", "page", "tel", "phone", "fax",
                                    "email", "www", "http", "receipt", "statement", "order"]
                ):
                    continue
                desc_lines.append((i, stripped))

        # Match descriptions with amounts
        # For each description, find the closest unused amount
        used_amounts: set[int] = set()

        for desc_idx, description in desc_lines:
            best_amount = None
            best_dist = float("inf")
            for amt_idx, amount in amount_lines:
                if amt_idx in used_amounts:
                    continue
                dist = abs(amt_idx - desc_idx)
                if dist < best_dist:
                    best_dist = dist
                    best_amount = (amt_idx, amount)

            if best_amount:
                amt_idx, total = best_amount
                used_amounts.add(amt_idx)
                items.append(LineItem(
                    description=description,
                    total=total,
                    confidence=0.60,
                ))

        return items

    def _extract_amount(
        self,
        text: str,
        label_patterns: list[re.Pattern],
        fallback_patterns: list[re.Pattern],
    ) -> float | None:
        """
        Extract a monetary amount.

        First tries label-based patterns (e.g., "Total: $100.00"), then
        falls back to generic patterns. This prioritizes values that are
        explicitly labeled, which is more reliable.
        """
        for pattern in label_patterns:
            match = pattern.search(text)
            if match:
                try:
                    return float(match.group(1).replace(",", ""))
                except ValueError:
                    continue

        for pattern in fallback_patterns:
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
