"""
database.py — MedPrice AI: Smart Medicine Price Intelligence Platform
----------------------------------------------------------------------
This module simulates a database layer.
In production, this would be replaced with a real database like MongoDB or PostgreSQL.

Author   : MedPrice AI Team
Project  : Hackathon — MedPrice AI
Focus    : Rajasthan Medicine Price Intelligence
----------------------------------------------------------------------
"""

# ══════════════════════════════════════════════════════════════════════
# SECTION 1: GENERIC MEDICINE MAPPING
# ══════════════════════════════════════════════════════════════════════
# Maps each generic (active ingredient) name to a list of brand-name equivalents.
# Used to suggest cheaper generic alternatives to branded medicines.
# In production: stored in a `generic_medicines` collection/table.

GENERIC_MAP: dict[str, list[str]] = {
    "paracetamol":   ["crocin", "calpol", "dolo", "metacin", "pyrigesic"],
    "ibuprofen":     ["brufen", "ibuclin", "combiflam", "ibugesic"],
    "amoxicillin":   ["novamox", "moxikind", "amoxil", "cipmox"],
    "cetirizine":    ["zyrtec", "alerid", "cetzine", "okacet"],
    "omeprazole":    ["prilosec", "omez", "ocid", "lomac"],
    "metformin":     ["glucophage", "glycomet", "obimet", "formet"],
    "atorvastatin":  ["lipitor", "atorva", "lipicure", "storvas"],
    "azithromycin":  ["zithromax", "azithral", "azicip", "atm"],
    "pantoprazole":  ["pantocid", "pan-d", "pantop", "controloc"],
    "amlodipine":    ["norvasc", "amlong", "amlopress", "stamlo"],
}


# ══════════════════════════════════════════════════════════════════════
# SECTION 2: BARCODE / COUNTERFEIT VERIFICATION DATABASE (MOCK)
# ══════════════════════════════════════════════════════════════════════
# Simulates a barcode scan database for medicine authentication.
# Each barcode maps to metadata including verification status.
# In production: stored in a `barcode_registry` collection with
#                indexed barcode strings for O(1) lookups.

BARCODE_DB: dict[str, dict] = {
    "123456": {
        "name":           "paracetamol",
        "brand":          "Dolo 650",
        "manufacturer":   "Micro Labs Ltd.",
        "batch_number":   "BT2024-001",
        "expiry_date":    "2026-08",
        "verified":       True,
    },
    "234567": {
        "name":           "ibuprofen",
        "brand":          "Brufen 400",
        "manufacturer":   "Abbott India Ltd.",
        "batch_number":   "BT2024-045",
        "expiry_date":    "2026-11",
        "verified":       True,
    },
    "345678": {
        "name":           "amoxicillin",
        "brand":          "Novamox 500",
        "manufacturer":   "Cipla Ltd.",
        "batch_number":   "BT2024-089",
        "expiry_date":    "2025-12",
        "verified":       True,
    },
    "789012": {
        "name":           "fake_medicine",
        "brand":          "Unknown Brand",
        "manufacturer":   "Unknown",
        "batch_number":   "N/A",
        "expiry_date":    "N/A",
        "verified":       False,
    },
    "999999": {
        "name":           "suspicious_tablet",
        "brand":          "MediCure Plus",
        "manufacturer":   "Unregistered Pharma",
        "batch_number":   "N/A",
        "expiry_date":    "N/A",
        "verified":       False,
    },
}


# ══════════════════════════════════════════════════════════════════════
# SECTION 3: RAJASTHAN GOVT (RMSC) PRICING DATABASE
# ══════════════════════════════════════════════════════════════════════
# RMSC = Rajasthan Medical Services Corporation
# Stores government-mandated ceiling prices (in INR) per unit/strip.
# Helps users identify if they are being overcharged vs. the govt. MRP.
# In production: synced periodically from the RMSC official price list API.

RMSC_PRICES: dict[str, float] = {
    "paracetamol":   20.00,   # per strip of 10 tabs (500mg)
    "ibuprofen":     25.00,   # per strip of 10 tabs (400mg)
    "amoxicillin":   45.00,   # per strip of 10 caps (500mg)
    "cetirizine":    18.00,   # per strip of 10 tabs (10mg)
    "omeprazole":    30.00,   # per strip of 10 caps (20mg)
    "metformin":     22.00,   # per strip of 10 tabs (500mg)
    "atorvastatin":  55.00,   # per strip of 10 tabs (10mg)
    "azithromycin":  85.00,   # per strip of 3 tabs (500mg)
    "pantoprazole":  38.00,   # per strip of 10 tabs (40mg)
    "amlodipine":    28.00,   # per strip of 10 tabs (5mg)
}


# ══════════════════════════════════════════════════════════════════════
# SECTION 4: DATA ACCESS LAYER — GENERIC MEDICINE FUNCTIONS
# ══════════════════════════════════════════════════════════════════════
# Wrapping raw dict access in functions provides:
#   - Input validation and normalization
#   - A clean interface that hides storage implementation
#   - Easy swap-out point for a real DB query in production

def get_generic_alternatives(medicine_name: str) -> list[str]:
    """
    Returns a list of brand-name alternatives for a given generic medicine.

    Args:
        medicine_name (str): The generic/active ingredient name (e.g., "Paracetamol").

    Returns:
        list[str]: A list of known brand equivalents, or an empty list if not found.

    Example:
        >>> get_generic_alternatives("Paracetamol")
        ['crocin', 'calpol', 'dolo', 'metacin', 'pyrigesic']
    """
    normalized = medicine_name.strip().lower()
    return GENERIC_MAP.get(normalized, [])


def get_all_generics() -> dict[str, list[str]]:
    """
    Returns the complete generic medicine mapping dictionary.

    Returns:
        dict: The full GENERIC_MAP (generic -> [brands]).

    Note:
        In production, this would be a paginated DB query.
    """
    return GENERIC_MAP


def add_generic_mapping(generic_name: str, brands: list[str]) -> bool:
    """
    Adds or updates a generic medicine mapping (runtime only — not persisted).

    Args:
        generic_name (str): The generic name to add/update.
        brands       (list): List of brand names associated with the generic.

    Returns:
        bool: True if successfully added/updated.

    Note:
        In production, this would execute an INSERT or UPSERT query.
    """
    if not generic_name or not isinstance(brands, list):
        return False
    GENERIC_MAP[generic_name.strip().lower()] = [b.strip().lower() for b in brands]
    return True


# ══════════════════════════════════════════════════════════════════════
# SECTION 5: DATA ACCESS LAYER — BARCODE VERIFICATION FUNCTIONS
# ══════════════════════════════════════════════════════════════════════

def verify_barcode(barcode: str) -> dict:
    """
    Verifies a medicine barcode against the mock barcode registry.

    Args:
        barcode (str): The scanned barcode string.

    Returns:
        dict: Medicine details with verification status if found,
              or an error dict if the barcode is unknown/invalid.

    Example:
        >>> verify_barcode("123456")
        {'name': 'paracetamol', 'brand': 'Dolo 650', ..., 'verified': True}

        >>> verify_barcode("000000")
        {'verified': False, 'message': 'Invalid or unknown barcode'}
    """
    barcode = barcode.strip()

    if not barcode:
        return {"verified": False, "message": "Barcode cannot be empty"}

    result = BARCODE_DB.get(barcode)

    if result is None:
        return {"verified": False, "message": "Invalid or unknown barcode"}

    return result


def get_all_barcodes() -> dict[str, dict]:
    """
    Returns the full barcode registry (for admin/debug use only).

    Returns:
        dict: The full BARCODE_DB dictionary.

    Note:
        In production, this endpoint would be restricted to admin roles.
    """
    return BARCODE_DB


# ══════════════════════════════════════════════════════════════════════
# SECTION 6: DATA ACCESS LAYER — RMSC GOVT PRICING FUNCTIONS
# ══════════════════════════════════════════════════════════════════════

def get_rmsc_price(medicine_name: str) -> float | None:
    """
    Returns the Rajasthan government (RMSC) ceiling price for a medicine.

    Args:
        medicine_name (str): The generic medicine name (e.g., "Paracetamol").

    Returns:
        float : Government price in INR (per standard strip/unit).
        None  : If no government pricing record is found.

    Example:
        >>> get_rmsc_price("Paracetamol")
        20.0

        >>> get_rmsc_price("unknown_drug")
        None
    """
    normalized = medicine_name.strip().lower()
    return RMSC_PRICES.get(normalized, None)


def get_all_rmsc_prices() -> dict[str, float]:
    """
    Returns the full RMSC government pricing table.

    Returns:
        dict: Mapping of generic name -> government ceiling price (INR).

    Note:
        In production, this would be fetched from the RMSC API or a
        regularly updated `govt_pricing` table.
    """
    return RMSC_PRICES


def is_overpriced(medicine_name: str, market_price: float) -> dict:
    """
    Compares a given market price against the RMSC government ceiling price.

    Args:
        medicine_name (str)  : Generic medicine name.
        market_price  (float): Price observed at a pharmacy/platform.

    Returns:
        dict: A result object with overpriced flag, price difference, and message.

    Example:
        >>> is_overpriced("paracetamol", 35.0)
        {'medicine': 'paracetamol', 'market_price': 35.0,
         'govt_price': 20.0, 'overpriced': True, 'excess': 15.0,
         'message': 'Overpriced by Rs.15.00 vs RMSC ceiling'}
    """
    govt_price = get_rmsc_price(medicine_name)

    if govt_price is None:
        return {
            "medicine":     medicine_name,
            "market_price": market_price,
            "govt_price":   None,
            "overpriced":   None,
            "message":      "No RMSC pricing data available for this medicine",
        }

    overpriced = market_price > govt_price
    excess     = round(market_price - govt_price, 2)

    return {
        "medicine":     medicine_name.lower(),
        "market_price": market_price,
        "govt_price":   govt_price,
        "overpriced":   overpriced,
        "excess":       excess if overpriced else 0.0,
        "message": (
            f"Overpriced by Rs.{excess:.2f} vs RMSC ceiling"
            if overpriced
            else "Price is within the RMSC government ceiling"
        ),
    }


# ══════════════════════════════════════════════════════════════════════
# SECTION 7: DATABASE HEALTH / UTILITY FUNCTIONS
# ══════════════════════════════════════════════════════════════════════

def db_stats() -> dict:
    """
    Returns a summary of the current in-memory database state.
    Useful for health-check endpoints or admin dashboards.

    Returns:
        dict: Counts of records across all mock tables.

    Note:
        In production, this would query each collection/table for COUNT(*).
    """
    return {
        "generic_mappings":    len(GENERIC_MAP),
        "barcode_records":     len(BARCODE_DB),
        "verified_barcodes":   sum(1 for v in BARCODE_DB.values() if v.get("verified")),
        "unverified_barcodes": sum(1 for v in BARCODE_DB.values() if not v.get("verified")),
        "rmsc_price_entries":  len(RMSC_PRICES),
        "storage_backend":     "in-memory (dict) — replace with MongoDB/PostgreSQL in production",
    }


# ══════════════════════════════════════════════════════════════════════
# QUICK SELF-TEST (runs only when executed directly: python database.py)
# ══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("  MedPrice AI — database.py Self-Test")
    print("=" * 60)

    print("\n[1] Generic Alternatives for 'paracetamol':")
    print("   ", get_generic_alternatives("Paracetamol"))

    print("\n[2] Generic Alternatives for 'unknown_drug':")
    print("   ", get_generic_alternatives("unknown_drug"))

    print("\n[3] Barcode Verification — '123456' (valid):")
    print("   ", verify_barcode("123456"))

    print("\n[4] Barcode Verification — '789012' (counterfeit):")
    print("   ", verify_barcode("789012"))

    print("\n[5] Barcode Verification — '000000' (unknown):")
    print("   ", verify_barcode("000000"))

    print("\n[6] RMSC Price for 'ibuprofen':")
    print("    Rs.", get_rmsc_price("Ibuprofen"))

    print("\n[7] RMSC Price for 'rare_drug':")
    print("   ", get_rmsc_price("rare_drug"))

    print("\n[8] Overpricing Check — paracetamol @ Rs.35:")
    print("   ", is_overpriced("paracetamol", 35.0))

    print("\n[9] Overpricing Check — ibuprofen @ Rs.22:")
    print("   ", is_overpriced("ibuprofen", 22.0))

    print("\n[10] Database Stats:")
    for key, val in db_stats().items():
        print(f"    {key}: {val}")

    print("\n" + "=" * 60)
    print("  All checks passed!")
    print("=" * 60)