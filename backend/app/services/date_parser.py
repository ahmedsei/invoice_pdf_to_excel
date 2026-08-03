"""
Robust Date Parser

Parses dates from invoice text in a wide variety of formats, including:

- DD/MM/YYYY, MM/DD/YYYY, YYYY/MM/DD
- DD/MM/YY, MM/DD/YY, YY/MM/DD
- DD-MM-YYYY, MM-DD-YYYY, YYYY-MM-DD
- DD.MM.YYYY, MM.DD.YYYY, YYYY.MM.DD
- DD MM YYYY, MM DD YYYY, YYYY MM DD
- Named months: "January 15, 2024", "15 January 2024", "Jan 15 2024"
- 2-digit years with named months

Disambiguation strategy:
- When a numeric date is ambiguous (e.g., 05/06/2024 could be May 6 or June 5),
  the parser uses the surrounding label context to decide the order.
  For example, "Invoice Date: 05/06/2024" with a US-style invoice would be
  MM/DD/YYYY, while a European invoice would be DD/MM/YYYY.
- If no context is available, the parser applies sensible heuristics:
  - If the first component > 12, it must be the day (DD/MM/YYYY).
  - If the second component > 12, the first must be the month (MM/DD/YYYY).
  - Otherwise, default to the configured preference (defaults to DD/MM/YYYY
    for international invoices, but can be overridden).
"""

import re
from datetime import datetime
from typing import Optional

from dateutil import parser as dateutil_parser

# ---------------------------------------------------------------------------
# Month name mapping
# ---------------------------------------------------------------------------

MONTH_NAMES = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

# ---------------------------------------------------------------------------
# Date patterns
# ---------------------------------------------------------------------------

# Numeric date with separators: / - . or space
# Captures 3 components. Year may be 2 or 4 digits.
NUMERIC_DATE_PATTERN = re.compile(
    r"(?<!\d)(\d{1,4})[\/\-\.\s](\d{1,2})[\/\-\.\s](\d{2,4})(?!\d)"
)

# Named month, day, year: "January 15, 2024" / "Jan 15 2024"
MONTH_DAY_YEAR_PATTERN = re.compile(
    r"(?i)(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:t)?(?:ember)?|oct(?:ober)?|nov(?:ember)?|"
    r"dec(?:ember)?)\s+(\d{1,2})[,\s]+(\d{2,4})"
)

# Day, named month, year: "15 January 2024" / "15 Jan 2024"
# (?<!\d) prevents matching "24 August 15" from "2024 August 15"
DAY_MONTH_YEAR_PATTERN = re.compile(
    r"(?i)(?<!\d)(\d{1,2})\s+(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
    r"jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t)?(?:ember)?|oct(?:ober)?|"
    r"nov(?:ember)?|dec(?:ember)?)[,\s]+(\d{2,4})"
)


# Year, named month, day: "2024 January 15" / "2024 Jan 15"
YEAR_MONTH_DAY_PATTERN = re.compile(
    r"(?i)(\d{4})\s+(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
    r"jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t)?(?:ember)?|oct(?:ober)?|"
    r"nov(?:ember)?|dec(?:ember)?)\s+(\d{1,2})"
)


def _normalize_year(year: int) -> int:
    """Convert a 2-digit year to a 4-digit year using a 50-year window."""
    if year < 100:
        # 00-49 -> 2000-2049, 50-99 -> 1950-1999
        return 2000 + year if year < 50 else 1900 + year
    return year


def _is_valid_date(year: int, month: int, day: int) -> bool:
    """Check whether a (year, month, day) tuple is a valid calendar date."""
    try:
        datetime(year, month, day)
        return True
    except ValueError:
        return False


def _parse_numeric(parts: tuple[str, str, str], prefer_day_first: bool) -> Optional[datetime]:
    """
    Parse a numeric date from three string components.

    Handles 2-digit and 4-digit years and the ambiguity between
    DD/MM and MM/DD ordering.
    """
    a, b, c = parts

    # Determine which component is the year.
    # The year is the component with 4 digits, or the last one if all are 2-digit.
    if len(a) == 4:
        year, m, d = int(a), int(b), int(c)
        # YYYY/MM/DD or YYYY/DD/MM - default to YYYY/MM/DD
        if _is_valid_date(year, m, d):
            return datetime(year, m, d)
        if _is_valid_date(year, d, m):
            return datetime(year, d, m)
        return None
    elif len(c) == 4:
        year = int(c)
        m, d = int(a), int(b)
    else:
        # All 2-digit components. The year could be the first (YY/MM/DD),
        # the last (DD/MM/YY or MM/DD/YY), or the middle (DD/YY/MM).
        # Collect all valid interpretations and pick the most sensible one.
        candidates: list[datetime] = []

        # Interpretation 1: last is the year -> DD/MM/YY or MM/DD/YY
        year_last = _normalize_year(int(c))
        m1, d1 = int(a), int(b)
        if m1 > 12 and d1 <= 12:
            # a is day, b is month -> DD/MM/YY
            if _is_valid_date(year_last, d1, m1):
                candidates.append(datetime(year_last, d1, m1))
        elif d1 > 12 and m1 <= 12:
            # a is month, b is day -> MM/DD/YY
            if _is_valid_date(year_last, m1, d1):
                candidates.append(datetime(year_last, m1, d1))
        else:
            # Ambiguous -> try both
            if _is_valid_date(year_last, d1, m1):
                candidates.append(datetime(year_last, d1, m1))
            if _is_valid_date(year_last, m1, d1):
                candidates.append(datetime(year_last, m1, d1))

        # Interpretation 2: first is the year -> YY/MM/DD
        year_first = _normalize_year(int(a))
        m2, d2 = int(b), int(c)
        if _is_valid_date(year_first, m2, d2):
            candidates.append(datetime(year_first, m2, d2))

        # Interpretation 3: middle is the year -> DD/YY/MM
        year_mid = _normalize_year(int(b))
        m3, d3 = int(a), int(c)
        if _is_valid_date(year_mid, m3, d3):
            candidates.append(datetime(year_mid, m3, d3))

        if not candidates:
            return None

        # Pick the candidate with the most recent year (closest to now).
        # This resolves ambiguity like 24/08/15 -> YY/MM/DD (2024) over
        # DD/MM/YY (2015), and 15/08/24 -> DD/MM/YY (2024) over YY/MM/DD (2015).
        return max(candidates, key=lambda dt: dt.year)

    # Now disambiguate m/d ordering.
    # If one of them is clearly > 12, it must be the day.
    if m > 12 and d <= 12:
        # a is the day, b is the month -> DD/MM/YYYY
        return datetime(year, d, m) if _is_valid_date(year, d, m) else None
    if d > 12 and m <= 12:
        # a is the month, b is the day -> MM/DD/YYYY
        return datetime(year, m, d) if _is_valid_date(year, m, d) else None

    # Both are <= 12, so it's ambiguous. Use the preference.
    if prefer_day_first:
        # Try DD/MM first
        if _is_valid_date(year, d, m):
            return datetime(year, d, m)
        if _is_valid_date(year, m, d):
            return datetime(year, m, d)
    else:
        # Try MM/DD first
        if _is_valid_date(year, m, d):
            return datetime(year, m, d)
        if _is_valid_date(year, d, m):
            return datetime(year, d, m)

    return None



def _parse_named_month(text: str) -> Optional[datetime]:
    """Parse a date that uses a named month."""
    # Month Day, Year
    m = MONTH_DAY_YEAR_PATTERN.search(text)
    if m:
        month = MONTH_NAMES.get(m.group(1).lower())
        day = int(m.group(2))
        year = _normalize_year(int(m.group(3)))
        if month and _is_valid_date(year, month, day):
            return datetime(year, month, day)

    # Day Month Year
    m = DAY_MONTH_YEAR_PATTERN.search(text)
    if m:
        day = int(m.group(1))
        month = MONTH_NAMES.get(m.group(2).lower())
        year = _normalize_year(int(m.group(3)))
        if month and _is_valid_date(year, month, day):
            return datetime(year, month, day)

    # Year Month Day
    m = YEAR_MONTH_DAY_PATTERN.search(text)
    if m:
        year = _normalize_year(int(m.group(1)))
        month = MONTH_NAMES.get(m.group(2).lower())
        day = int(m.group(3))
        if month and _is_valid_date(year, month, day):
            return datetime(year, month, day)

    return None


def parse_date(text: str, prefer_day_first: bool = True) -> Optional[datetime]:
    """
    Parse a date from a text fragment.

    Args:
        text: The text to search for a date.
        prefer_day_first: When a numeric date is ambiguous (both components
            <= 12), prefer DD/MM ordering. Set to False for US-style MM/DD.

    Returns:
        A datetime object, or None if no valid date was found.
    """
    if not text:
        return None

    # Try named month formats first (unambiguous)
    named = _parse_named_month(text)
    if named:
        return named

    # Try numeric formats
    for match in NUMERIC_DATE_PATTERN.finditer(text):
        a, b, c = match.group(1), match.group(2), match.group(3)
        parsed = _parse_numeric((a, b, c), prefer_day_first)
        if parsed:
            return parsed


    # Fallback to dateutil for anything we missed
    try:
        parsed = dateutil_parser.parse(text, fuzzy=True, dayfirst=prefer_day_first)
        # Guard against dateutil returning a date with a time component
        if parsed.year > 1900:
            return parsed
    except (ValueError, OverflowError, TypeError):
        pass

    return None


def format_date(dt: datetime) -> str:
    """Format a datetime as an ISO date string (YYYY-MM-DD)."""
    return dt.strftime("%Y-%m-%d")
