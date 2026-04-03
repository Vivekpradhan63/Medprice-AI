# =============================================================================
# fetch_data.py — MedPrice AI: Smart Medicine Price Intelligence Platform
# =============================================================================
# PURPOSE:
#   Acts as the core data-fetching layer for MedPrice AI.
#   Currently uses mock/simulated data for hackathon purposes.
#   Structured to allow seamless future integration with real APIs or scrapers.
#
# AUTHOR:   MedPrice AI Team
# VERSION:  1.0.0 (Hackathon Build)
# =============================================================================

import random

# Import allowed platforms and logging flag from central config
# config.py should define:
#   PLATFORMS = ["1mg", "pharmeasy", "netmeds"]
#   ENABLE_LOGGING = True
try:
    from config import PLATFORMS, ENABLE_LOGGING, PLATFORM_TYPES, PLATFORM_URLS
except ImportError:
    # Fallback defaults if config.py is not present (safe for standalone testing)
    PLATFORMS = ["1mg", "pharmeasy", "netmeds", "Apollo Pharmacy", "MedPlus"]
    ENABLE_LOGGING = True
    PLATFORM_TYPES = {
        "1mg": "online", "pharmeasy": "online", "netmeds": "online",
        "Apollo Pharmacy": "physical", "MedPlus": "physical",
    }
    PLATFORM_URLS = {
        "1mg": "https://www.1mg.com",
        "pharmeasy": "https://pharmeasy.in",
        "netmeds": "https://www.netmeds.com",
        "Apollo Pharmacy": None,
        "MedPlus": None,
    }


# =============================================================================
# 📦 MOCK DATABASE
# =============================================================================
# Simulates a real medicine price database across platforms.
# In production, this block would be replaced by live API calls.
# Keys are lowercase medicine names for consistent lookups.

MEDICINE_DATABASE: dict[str, list[dict]] = {
    "paracetamol": [
        {"platform": "1mg",              "price": 35},
        {"platform": "pharmeasy",         "price": 50},
        {"platform": "netmeds",           "price": 70},
        {"platform": "Apollo Pharmacy",   "price": 42},
        {"platform": "MedPlus",           "price": 38},
    ],
    "crocin": [
        {"platform": "1mg",              "price": 60},
        {"platform": "pharmeasy",         "price": 75},
        {"platform": "netmeds",           "price": 68},
        {"platform": "Apollo Pharmacy",   "price": 65},
        {"platform": "MedPlus",           "price": 62},
    ],
    "aspirin": [
        {"platform": "1mg",              "price": 25},
        {"platform": "pharmeasy",         "price": 30},
        {"platform": "netmeds",           "price": 28},
        {"platform": "Apollo Pharmacy",   "price": 27},
        {"platform": "MedPlus",           "price": 26},
    ],
    "ibuprofen": [
        {"platform": "1mg",              "price": 55},
        {"platform": "pharmeasy",         "price": 60},
        {"platform": "netmeds",           "price": 58},
        {"platform": "Apollo Pharmacy",   "price": 57},
        {"platform": "MedPlus",           "price": 54},
    ],
    "amoxicillin": [
        {"platform": "1mg",              "price": 120},
        {"platform": "pharmeasy",         "price": 135},
        {"platform": "netmeds",           "price": 115},
        {"platform": "Apollo Pharmacy",   "price": 125},
        {"platform": "MedPlus",           "price": 118},
    ],
    "metformin": [
        {"platform": "1mg",              "price": 45},
        {"platform": "pharmeasy",         "price": 52},
        {"platform": "netmeds",           "price": 48},
        {"platform": "Apollo Pharmacy",   "price": 50},
        {"platform": "MedPlus",           "price": 46},
    ],
    "cetirizine": [
        {"platform": "1mg",              "price": 30},
        {"platform": "pharmeasy",         "price": 38},
        {"platform": "netmeds",           "price": 34},
        {"platform": "Apollo Pharmacy",   "price": 33},
        {"platform": "MedPlus",           "price": 31},
    ],
    "omeprazole": [
        {"platform": "1mg",              "price": 80},
        {"platform": "pharmeasy",         "price": 95},
        {"platform": "netmeds",           "price": 88},
        {"platform": "Apollo Pharmacy",   "price": 85},
        {"platform": "MedPlus",           "price": 82},
    ],
    "azithromycin": [
        {"platform": "1mg",              "price": 150},
        {"platform": "pharmeasy",         "price": 165},
        {"platform": "netmeds",           "price": 145},
        {"platform": "Apollo Pharmacy",   "price": 155},
        {"platform": "MedPlus",           "price": 148},
    ],
    "atorvastatin": [
        {"platform": "1mg",              "price": 200},
        {"platform": "pharmeasy",         "price": 220},
        {"platform": "netmeds",           "price": 195},
        {"platform": "Apollo Pharmacy",   "price": 210},
        {"platform": "MedPlus",           "price": 198},
    ],
}


# =============================================================================
# 🔧 HELPER: LOGGING UTILITY
# =============================================================================

def _log(message: str) -> None:
    """
    Internal logging utility.
    Prints messages only when ENABLE_LOGGING is True in config.

    Args:
        message (str): The message to log.
    """
    if ENABLE_LOGGING:
        print(f"[MedPrice AI] {message}")


# =============================================================================
# 🔧 HELPER: PRICE VARIATION SIMULATOR
# =============================================================================

def simulate_price_variation(price: float) -> float:
    """
    Simulates real-world price fluctuation by applying a random ±10% variation.

    This models how prices on live platforms change due to:
    - Stock availability
    - Demand spikes
    - Promotional discounts
    - Supplier pricing changes

    Args:
        price (float): The base price of the medicine.

    Returns:
        float: Adjusted price, rounded to 2 decimal places.
    """
    # Generate a random factor between -10% and +10%
    variation_factor = random.uniform(-0.10, 0.10)

    # Apply the variation and round for clean output
    adjusted_price = round(price * (1 + variation_factor), 2)

    return adjusted_price


# =============================================================================
# 🔧 HELPER: OUTPUT STANDARDIZER
# =============================================================================

def _build_entry(name: str, platform: str, price: float, is_local: bool = True) -> dict:
    """
    Builds a standardized medicine price entry dict.

    Schema:
        {
            "name":     str   — Normalized medicine name
            "platform": str   — Platform identifier (e.g., "1mg")
            "price":    float — Price after simulated variation
            "is_local": bool  — Indicates if available locally or far away
            "type":     str   — "online" or "physical"
            "url":      str|None — Website URL for online platforms
        }
    """
    return {
        "name":     name,
        "platform": platform,
        "price":    simulate_price_variation(price),
        "is_local": is_local,
        "type":     PLATFORM_TYPES.get(platform, "online"),
        "url":      PLATFORM_URLS.get(platform),
    }


# =============================================================================
# 🌐 FUTURE-READY PLACEHOLDERS: Per-Platform Fetchers
# =============================================================================
# These functions are intentional stubs.
# When real APIs or scrapers are ready, implement each independently
# without touching get_medicine_data() — keeping concerns separated.

def fetch_from_1mg(query: str) -> list[dict]:
    """
    [PLACEHOLDER] Fetches medicine prices from the 1mg API.

    TODO:
        - Integrate with 1mg's official product search API.
        - Parse JSON response and map to standardized schema.
        - Handle pagination, rate limits, and auth tokens.

    Args:
        query (str): Medicine name to search.

    Returns:
        list[dict]: List of standardized price records from 1mg.
    """
    pass


def fetch_from_pharmeasy(query: str) -> list[dict]:
    """
    [PLACEHOLDER] Fetches medicine prices from the PharmEasy API.

    TODO:
        - Integrate with PharmEasy's product catalog endpoint.
        - Handle session-based or token-based authentication.
        - Map platform-specific fields to standardized schema.

    Args:
        query (str): Medicine name to search.

    Returns:
        list[dict]: List of standardized price records from PharmEasy.
    """
    pass


def fetch_from_netmeds(query: str) -> list[dict]:
    """
    [PLACEHOLDER] Fetches medicine prices from the Netmeds API.

    TODO:
        - Integrate with Netmeds product search endpoint.
        - Handle errors like out-of-stock or unavailable medicines.
        - Normalize currency and quantity formats if needed.

    Args:
        query (str): Medicine name to search.

    Returns:
        list[dict]: List of standardized price records from Netmeds.
    """
    pass


# =============================================================================
# 🚀 MAIN PUBLIC FUNCTION
# =============================================================================

def get_medicine_data(query: str) -> list[dict]:
    """
    Core function of fetch_data.py.

    Given a medicine name, returns a list of price records from
    all platforms enabled in config.PLATFORMS.

    Steps:
        1. Validate and normalize the query string.
        2. Log the fetch attempt.
        3. Look up the medicine in MEDICINE_DATABASE.
        4. Filter results by allowed platforms (from config).
        5. Apply price variation for realism.
        6. Return standardized records.

    Args:
        query (str): The medicine name to search (case-insensitive).

    Returns:
        list[dict]: A list of price records, each in the format:
            {
                "name":     str,
                "platform": str,
                "price":    float
            }
        Returns an empty list if:
            - query is empty or whitespace
            - medicine is not found in the database
            - no results match the allowed platforms

    Example:
        >>> get_medicine_data("Paracetamol")
        [
            {"name": "paracetamol", "platform": "1mg",       "price": 36.50},
            {"name": "paracetamol", "platform": "pharmeasy", "price": 48.20},
            {"name": "paracetamol", "platform": "netmeds",   "price": 72.10},
        ]
    """

    # ── Step 1: Input Validation ──────────────────────────────────────────────
    # Guard against empty or whitespace-only queries to avoid meaningless lookups
    if not query or not query.strip():
        _log("Empty query received. Returning empty list.")
        return []

    # ── Step 2: Normalize Input ───────────────────────────────────────────────
    # Lowercase + strip ensures "  Paracetamol  " matches "paracetamol" in DB
    normalized_query = query.strip().lower()

    # ── Step 3: Log the Fetch Attempt ─────────────────────────────────────────
    _log(f"Fetching data for: {normalized_query}")

    # ── Step 4: Database Lookup ───────────────────────────────────────────────
    # Retrieve raw records; default to empty list if medicine not found
    raw_records = MEDICINE_DATABASE.get(normalized_query, [])
    is_local = True

    if not raw_records:
        _log(f"No data found for '{normalized_query}' in local database. Returning empty.")
        return []

    _log(f"Data found for '{normalized_query}' — processing {len(raw_records)} record(s).")

    # ── Step 5: Filter by Allowed Platforms & Build Standardized Output ───────
    # Only include platforms listed in config.PLATFORMS
    results = []
    for record in raw_records:
        platform = record.get("platform")
        base_price = record.get("price")

        # Skip this record if its platform isn't in the allowed list
        if platform not in PLATFORMS:
            _log(f"Skipping platform '{platform}' (not in config.PLATFORMS).")
            continue

        # Build and append the standardized entry with price variation applied
        entry = _build_entry(
            name=normalized_query,
            platform=platform,
            price=base_price,
            is_local=is_local,
        )
        results.append(entry)

    # ── Step 6: Final Log & Return ────────────────────────────────────────────
    _log(f"Returning {len(results)} result(s) for '{normalized_query}'.")
    return results


# =============================================================================
# 🧪 QUICK TEST — Run this file directly to verify behavior
# =============================================================================

if __name__ == "__main__":
    test_cases = [
        "Paracetamol",    # Valid medicine, mixed case
        "  crocin  ",     # Valid medicine with extra whitespace
        "ibuprofen",      # Valid medicine, lowercase
        "unknownmed",     # Invalid medicine — should return empty
        "",               # Empty string — should return empty
        "   ",            # Whitespace only — should return empty
    ]

    print("\n" + "=" * 60)
    print("  MedPrice AI — fetch_data.py Test Run")
    print("=" * 60)

    for case in test_cases:
        print(f"\n🔍 Query: {repr(case)}")
        results = get_medicine_data(case)
        if results:
            for r in results:
                print(f"   ✅  {r['platform']:<12} ₹{r['price']}")
        else:
            print("   ⚠️  No results returned.")

    print("\n" + "=" * 60 + "\n")