# =============================================================================
#  MedPrice AI – Smart Medicine Price Intelligence Platform
#  config.py | Central Configuration & Control Panel
# =============================================================================
#  All constants, thresholds, and platform settings live here.
#  Never hardcode values in other files — import from this module instead.
#
#  Usage:
#      from config import PLATFORMS, PRICE_OVER_THRESHOLD, API_PREFIX
# =============================================================================


# ----------------------------
# PLATFORM SETTINGS
# ----------------------------
# Supported pharmacy platforms for price scraping / API integration.
# Add or remove platforms here to control which sources are active.

PLATFORMS = [
    "1mg",
    "pharmeasy",
    "netmeds",
    "Apollo Pharmacy",
    "MedPlus",
]

# Human-readable display names mapped to platform keys
PLATFORM_DISPLAY_NAMES = {
    "1mg":              "1mg",
    "pharmeasy":        "PharmEasy",
    "netmeds":          "Netmeds",
    "Apollo Pharmacy":  "Apollo Pharmacy",
    "MedPlus":          "MedPlus",
}

# Platform type: "online" (e-pharmacy) or "physical" (local store)
PLATFORM_TYPES = {
    "1mg":              "online",
    "pharmeasy":        "online",
    "netmeds":          "online",
    "Apollo Pharmacy":  "physical",
    "MedPlus":          "physical",
}

# Website URLs for online platforms (physical ones have no URL)
PLATFORM_URLS = {
    "1mg":              "https://www.1mg.com",
    "pharmeasy":        "https://pharmeasy.in",
    "netmeds":          "https://www.netmeds.com",
    "Apollo Pharmacy":  None,
    "MedPlus":          None,
}


# ----------------------------
# PRICE ANALYSIS SETTINGS
# ----------------------------
# Thresholds used to classify a medicine's price relative to its fair price.
#
#   price > fair_price × OVER_THRESHOLD  →  "Overpriced"
#   price < fair_price × UNDER_THRESHOLD →  "Cheap / Discounted"
#   otherwise                            →  "Fair"

PRICE_OVER_THRESHOLD  = 1.2   # 120% of fair price → Overpriced
PRICE_UNDER_THRESHOLD = 0.8   # 80%  of fair price → Cheap / Discounted

# Labels returned in API responses for each classification bucket
PRICE_LABEL_OVERPRICED  = "Overpriced"
PRICE_LABEL_CHEAP       = "Cheap"
PRICE_LABEL_FAIR        = "Fair Price"


# ----------------------------
# AI MODEL SETTINGS
# ----------------------------
# Parameters that control how the fair-price prediction model
# computes its output range and rounds final values.

FAIR_PRICE_LOWER_MULTIPLIER = 0.8   # Lower bound = min_observed × 0.8
FAIR_PRICE_UPPER_MULTIPLIER = 1.1   # Upper bound = max_observed × 1.1
ROUND_DECIMALS              = 2     # Decimal places for all price outputs


# ----------------------------
# DEFAULT RESPONSE SETTINGS
# ----------------------------
# Fallback values used when data is missing or a request cannot be fulfilled.

DEFAULT_CURRENCY = "INR"
DEFAULT_MESSAGE  = "No data available"
DEFAULT_PRICE    = 0.0


# ----------------------------
# RAJASTHAN GOVT DATA (RMSC)
# ----------------------------
# Special integration with the Rajasthan Medical Services Corporation.
# Government-supplied medicines are significantly cheaper; the PRICE_FACTOR
# is applied to the market fair price to estimate the RMSC reference price.
#
# Set RMSC_ENABLED = False to disable this feature entirely.

RMSC_ENABLED      = True
RMSC_SOURCE       = "Rajasthan Medical Services Corporation"
RMSC_PRICE_FACTOR = 0.6   # Govt medicines are ~40% cheaper than market price
RMSC_PORTAL_URL   = "https://www.rmsc.rajasthan.gov.in"   # Official portal (placeholder)


# ----------------------------
# BARCODE & COUNTERFEIT CHECK
# ----------------------------
# Toggle barcode-based authenticity verification.
# When enabled, the barcode module validates each medicine scan
# against a trusted registry before displaying price results.

ENABLE_BARCODE_CHECK    = True
BARCODE_SCAN_TIMEOUT_S  = 5     # Max seconds to wait for barcode resolution
TRUSTED_BARCODE_SOURCES = [
    "GS1 India",
    "CDSCO Drug Registry",
]


# ----------------------------
# LOGGING SETTINGS
# ----------------------------
# Controls application-level logging behaviour.
# LOG_LEVEL options: "DEBUG" | "INFO" | "WARNING" | "ERROR" | "CRITICAL"

ENABLE_LOGGING = True
LOG_LEVEL      = "INFO"
LOG_FORMAT     = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
LOG_DATE_FMT   = "%Y-%m-%d %H:%M:%S"
LOG_TO_FILE    = False          # Set True to persist logs to disk
LOG_FILE_PATH  = "logs/medprice.log"


# ----------------------------
# API SETTINGS
# ----------------------------
# Core API versioning and routing configuration.
# All route prefixes in the app should reference API_PREFIX.

API_VERSION = "v1"
API_PREFIX  = "/api/v1"

# Request / response behaviour
REQUEST_TIMEOUT_S    = 10     # Outbound HTTP requests (scraper / 3rd-party APIs)
MAX_RESULTS_PER_PAGE = 20     # Pagination limit for list endpoints
CORS_ALLOWED_ORIGINS = ["*"]  # Restrict in production (e.g. your frontend domain)


# ----------------------------
# CACHE SETTINGS
# ----------------------------
# In-memory / Redis caching to avoid redundant price lookups.
# Set CACHE_ENABLED = False during local development if needed.

CACHE_ENABLED = True
CACHE_TTL_S   = 300   # Cache time-to-live: 5 minutes


# ----------------------------
# FUTURE EXTENSIONS (stubs)
# ----------------------------
# Uncomment and populate these sections as the project grows.

# -- Database --
# DB_HOST     = "localhost"
# DB_PORT     = 5432
# DB_NAME     = "medprice_db"
# DB_USER     = "admin"
# DB_PASSWORD = ""   # Load from environment variable in production

# -- Authentication --
# AUTH_ENABLED        = True
# JWT_SECRET_KEY      = ""   # Load from environment variable
# JWT_EXPIRY_HOURS    = 24

# -- External APIs --
# DRUG_API_BASE_URL   = "https://api.example-drug-registry.in"
# DRUG_API_KEY        = ""   # Load from environment variable

# =============================================================================
# config.py — MedPrice AI: Central Configuration
# =============================================================================
# All project-wide constants and toggles live here.
# fetch_data.py (and future modules) import from this file.
# =============================================================================

# Platforms enabled for price comparison.
# To disable a platform, simply remove it from this list.
PLATFORMS = ["1mg", "pharmeasy", "netmeds", "Apollo Pharmacy", "MedPlus"]

# Set to True to enable console logging inside fetch_data.py
ENABLE_LOGGING = True

"""
================================================================================
config.py — MedPrice AI: Central Configuration
================================================================================
All tuneable constants for the pricing intelligence engine live here.
Swap these values without touching a single line of model logic.
================================================================================
"""

# ---------------------------------------------------------------------------
# FAIR PRICE RANGE MULTIPLIERS
# ---------------------------------------------------------------------------
# These define how wide the fair price band is around the market average.
# Example: avg = ₹40  →  min = ₹40 × 0.85 = ₹34  |  max = ₹40 × 1.15 = ₹46

FAIR_PRICE_LOWER_MULTIPLIER: float = 0.85   # 15 % below average
FAIR_PRICE_UPPER_MULTIPLIER: float = 1.15   # 15 % above average

# ---------------------------------------------------------------------------
# ROUNDING PRECISION
# ---------------------------------------------------------------------------
ROUND_DECIMALS: int = 2     # e.g., ₹36.75 (use 0 for whole-rupee output)

# ---------------------------------------------------------------------------
# CONFIDENCE / ADAPTIVE RANGE SETTINGS  (Bonus Logic)
# ---------------------------------------------------------------------------
# If we have fewer than CONFIDENCE_THRESHOLD data points, the model widens
# the price band by ± CONFIDENCE_WIDE_BUFFER to reflect higher uncertainty.

CONFIDENCE_THRESHOLD: int   = 3     # minimum "reliable" data points
CONFIDENCE_WIDE_BUFFER: float = 0.05  # additional ± 5 % when data is sparse

# ---------------------------------------------------------------------------
# LOGGING
# ---------------------------------------------------------------------------
ENABLE_LOGGING: bool = True     # set False to silence pipeline logs