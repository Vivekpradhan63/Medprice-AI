"""
utils.py
========
MedPrice AI – Smart Medicine Price Intelligence Platform
--------------------------------------------------------
Reusable helper functions, business logic utilities, price
classification logic, and small transformations used across
the backend. Keep this file lightweight, clean, and modular.
"""

from config import (
    PRICE_OVER_THRESHOLD,
    PRICE_UNDER_THRESHOLD,
    DEFAULT_CURRENCY,
)


# ----------------------------
# PRICE UTILITIES
# ----------------------------

def classify_price(price: float, fair_range: dict) -> str:
    """
    Classify a medicine price relative to its fair price range.

    Args:
        price      (float): The actual/scraped price of the medicine.
        fair_range (dict):  A dict with keys "min" and "max" defining
                            the acceptable fair price band.
                            Example: {"min": 20.0, "max": 50.0}

    Returns:
        str: One of "Overpriced", "Fair", or "Cheap".

    Edge cases:
        - Returns "Unknown" if price or fair_range is None / malformed.
    """
    if price is None or not isinstance(fair_range, dict):
        return "Unknown"

    min_price = fair_range.get("min")
    max_price = fair_range.get("max")

    if min_price is None or max_price is None:
        return "Unknown"

    if price > max_price:
        return "Overpriced"
    elif price < min_price:
        return "Cheap"
    else:
        return "Fair"


def format_price(price: float) -> str:
    """
    Format a numeric price into a human-readable currency string.

    Args:
        price (float): The price value to format.

    Returns:
        str: Formatted price string using DEFAULT_CURRENCY symbol.
             Example: "₹35.00"
             Returns "N/A" if price is None or invalid.
    """
    if price is None:
        return "N/A"

    try:
        return f"{DEFAULT_CURRENCY}{float(price):.2f}"
    except (ValueError, TypeError):
        return "N/A"


def add_status_tag(status: str) -> str:
    """
    Append a visual emoji tag to a price status string for richer
    UI display and quick visual scanning.

    Args:
        status (str): A price status — "Overpriced", "Fair", or "Cheap".

    Returns:
        str: Status string with an emoji suffix.
             - "Overpriced ⚠️"
             - "Cheap 💰"
             - "Fair ✅"
             - Returns the original status unchanged if unrecognized.
    """
    if not status or not isinstance(status, str):
        return "Unknown"

    tag_map = {
        "Overpriced": "Overpriced ⚠️",
        "Cheap":      "Cheap 💰",
        "Fair":       "Fair ✅",
    }

    return tag_map.get(status, status)


# ----------------------------
# QUERY UTILITIES
# ----------------------------

def normalize_query(query: str) -> str:
    """
    Normalize a user-supplied medicine search query for consistent
    lookup and comparison.

    Steps:
        1. Strip leading/trailing whitespace.
        2. Convert to lowercase.

    Args:
        query (str): Raw query string from the user.

    Returns:
        str: Cleaned, lowercased query string.
             Returns empty string "" if query is None.
    """
    if not query:
        return ""

    return query.strip().lower()


def validate_query(query: str) -> bool:
    """
    Validate that a search query is non-empty and usable.

    Args:
        query (str): The query string to validate.

    Returns:
        bool: False if query is None, empty, or blank whitespace.
              True otherwise.
    """
    if not query or not query.strip():
        return False

    return True


# ----------------------------
# ALTERNATIVES UTILITIES
# ----------------------------

def get_alternatives(query: str, generic_map: dict) -> list:
    """
    Find generic or cheaper alternative medicines for a given query.

    Looks up the normalized query in the provided generic_map dict.
    The generic_map is typically imported from database.py and maps
    brand names to lists of generic/alternative names.

    Args:
        query       (str):  The medicine name to look up.
        generic_map (dict): A mapping of medicine names to alternatives.
                            Example: {"dolo": ["crocin", "calpol"]}

    Returns:
        list: A list of alternative medicine names (strings).
              Returns an empty list [] if none found or on error.

    Example:
        >>> get_alternatives("dolo", GENERIC_MAP)
        ["crocin", "calpol"]
    """
    if not query or not isinstance(generic_map, dict):
        return []

    normalized = normalize_query(query)
    return generic_map.get(normalized, [])


# ----------------------------
# GENERAL / MISC UTILITIES
# ----------------------------

def safe_float(value) -> float | None:
    """
    Safely convert a value to float without raising exceptions.

    Useful when parsing prices from scraped or user-submitted data
    that may contain unexpected types or formatting.

    Args:
        value: Any value to attempt float conversion on.

    Returns:
        float | None: Converted float, or None if conversion fails.
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def build_price_summary(medicine_name: str, price: float, fair_range: dict) -> dict:
    """
    Build a complete, ready-to-return price summary dict for a medicine.

    Combines classification, formatting, and emoji tagging into a single
    reusable helper — ideal for API response construction.

    Args:
        medicine_name (str):   Name of the medicine.
        price         (float): Actual price of the medicine.
        fair_range    (dict):  Fair price band {"min": ..., "max": ...}.

    Returns:
        dict: A structured summary with keys:
              - "medicine"       -> str
              - "price"          -> formatted string (e.g. "Rs.35.00")
              - "status"         -> "Overpriced" / "Fair" / "Cheap"
              - "status_display" -> status with emoji (e.g. "Fair")
              - "fair_range"     -> {"min": "Rs.X.XX", "max": "Rs.X.XX"}

    Example:
        {
            "medicine":       "Dolo 650",
            "price":          "Rs.35.00",
            "status":         "Fair",
            "status_display": "Fair",
            "fair_range":     {"min": "Rs.20.00", "max": "Rs.50.00"}
        }
    """
    status = classify_price(price, fair_range)

    return {
        "medicine":       medicine_name or "Unknown",
        "price":          format_price(price),
        "status":         status,
        "status_display": add_status_tag(status),
        "fair_range": {
            "min": format_price(fair_range.get("min") if fair_range else None),
            "max": format_price(fair_range.get("max") if fair_range else None),
        },
    }