"""
MedPrice AI – Smart Medicine Price Intelligence Platform
========================================================
Main entry point for the FastAPI backend.
Run from the project root with:

    uvicorn backend.main:app --reload

Handles routing, middleware, error handling, and response formatting.
"""

import sys
import os
import logging

# ── Path Setup (ensures all modules in backend/ are importable) ────────────────
ROOT_DIR    = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")

for _path in (ROOT_DIR, BACKEND_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)
# ──────────────────────────────────────────────────────────────────────────────

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

# ── Internal module imports ────────────────────────────────────────────────────
from fetch_data import get_medicine_data       # Scrapes/fetches live price data
from ai_model import predict_price             # AI model for fair price prediction
from utils import classify_price               # Classifies price as Fair/Cheap/Overpriced
from database import GENERIC_MAP               # Maps branded medicines → generics
# ──────────────────────────────────────────────────────────────────────────────


# ── Logger Setup ───────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("MedPriceAI")
# ──────────────────────────────────────────────────────────────────────────────


# ── App Initialization ─────────────────────────────────────────────────────────
app = FastAPI(
    title="MedPrice AI API",
    description="AI-powered medicine price comparison and fairness detection system",
    version="1.0.0",
    docs_url="/docs",         # Swagger UI  →  /docs
    redoc_url="/redoc",       # ReDoc UI    →  /redoc
    contact={
        "name": "MedPrice AI Team",
        "email": "support@medpriceai.com",
    },
)
# ──────────────────────────────────────────────────────────────────────────────


# ── CORS Middleware ────────────────────────────────────────────────────────────
# Allows all origins so the frontend can connect freely.
# Tighten `allow_origins` to specific domains before going to production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ──────────────────────────────────────────────────────────────────────────────


# ══════════════════════════════════════════════════════════════════════════════
# ROUTE 1 │ Root Health Check
# ══════════════════════════════════════════════════════════════════════════════
@app.get("/", tags=["Health"])
def root():
    """
    Health check endpoint.
    Confirms that the MedPrice AI backend is live and running.
    """
    logger.info("Root endpoint hit – backend is running.")
    return {"message": "MedPrice AI Backend Running"}


# ══════════════════════════════════════════════════════════════════════════════
# ROUTE 2 │ Medicine Search & Price Intelligence
# ══════════════════════════════════════════════════════════════════════════════
@app.get("/search", tags=["Medicine"])
def search_medicine(
    query: str = Query(
        ...,
        min_length=1,
        description="Medicine name to search (e.g. paracetamol, amoxicillin)",
        example="paracetamol",
    )
):
    """
    Core endpoint for medicine price intelligence.

    Pipeline:
      1. Validate & sanitize the incoming query
      2. Fetch live medicine prices from multiple platforms  (fetch_data.py)
      3. Run AI model to predict the fair price range        (ai_model.py)
      4. Classify each price as Cheap / Fair / Overpriced   (utils.py)
      5. Fetch generic alternatives from local database     (database.py)
      6. Find cheapest platform & generate savings insight
      7. Return a clean, structured JSON response
    """

    # ── Step 1: Sanitize & Log Incoming Query ─────────────────────────────────
    query = query.strip().lower()
    logger.info(f"[SEARCH]   Incoming query → '{query}'")

    if not query:
        logger.warning("[SEARCH]   Rejected: empty query.")
        raise HTTPException(
            status_code=400,
            detail="Query parameter cannot be empty. Please provide a medicine name.",
        )
    # ─────────────────────────────────────────────────────────────────────────

    # ── Step 2: Fetch Live Medicine Data ──────────────────────────────────────
    logger.info(f"[FETCH]    Fetching platform data for '{query}'...")
    raw_data = get_medicine_data(query)

    if not raw_data:
        logger.warning(f"[FETCH]    No results found for '{query}'.")
        return {
            "query": query,
            "message": f"No medicine data found for '{query}'. Try a different name.",
            "prices": [],
            "fair_price_range": {},
            "alternatives": [],
            "uses": "Unknown use case.",
            "cheapest_option": None,
            "insight": "No savings insight available",
        }
        
    MEDICAL_USES = {
        "paracetamol": "Mild pain relief and fever reduction.",
        "amoxicillin": "Antibiotic used to treat bacterial infections.",
        "cetirizine": "Antihistamine used to relieve allergy symptoms.",
        "azithromycin": "Macrolide antibiotic used for respiratory and skin infections.",
        "atorvastatin": "Statin used to lower cholesterol and prevent cardiovascular disease.",
    }
    uses_text = "General medical use. Please consult a doctor."
    for key, use_desc in MEDICAL_USES.items():
        if key in query:
            uses_text = use_desc
            break
    # ─────────────────────────────────────────────────────────────────────────

    # ── Step 3: AI-Based Fair Price Prediction ────────────────────────────────
    logger.info(f"[AI MODEL] Running price prediction for '{query}'...")
    try:
        fair_range = predict_price(raw_data)
        # Expected output shape: {"min": <float>, "max": <float>}
    except Exception as e:
        logger.error(f"[AI MODEL] Prediction failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="AI model failed to process price data. Please try again later.",
        )
    # ─────────────────────────────────────────────────────────────────────────

    # ── Step 4: Classify Each Platform Price ──────────────────────────────────
    logger.info(f"[CLASSIFY] Fair price range determined: {fair_range}")
    enriched_prices = []

    for entry in raw_data:
        try:
            status = classify_price(entry["price"], fair_range)
            # classify_price returns: "Cheap" | "Fair" | "Overpriced"
            enriched_prices.append(
                {
                    "platform": entry.get("platform", "Unknown"),
                    "price":    entry.get("price"),
                    "status":   status,
                    "is_local": entry.get("is_local", True),
                    "type":     entry.get("type", "online"),
                    "url":      entry.get("url"),
                }
            )
        except (KeyError, TypeError) as e:
            logger.warning(f"[CLASSIFY] Skipping malformed entry {entry}: {e}")
            continue

    logger.info(f"[CLASSIFY] {len(enriched_prices)} price(s) classified.")
    # ─────────────────────────────────────────────────────────────────────────

    # ── Step 5: Fetch Generic Alternatives from Database ──────────────────────
    logger.info(f"[DB]       Looking up generic alternatives for '{query}'...")
    alternatives = GENERIC_MAP.get(query, [])
    logger.info(f"[DB]       {len(alternatives)} alternative(s) found.")
    # ─────────────────────────────────────────────────────────────────────────

    # ── Step 6: Find Cheapest Option & Generate Savings Insight ───────────────
    cheapest = min(raw_data, key=lambda x: x["price"]) if raw_data else None
    if cheapest:
        savings = fair_range.get("max", 0) - cheapest["price"]
        insight = f"You can save ₹{int(savings)} by choosing {cheapest['platform']}"
    else:
        insight = "No savings insight available"

    logger.info(f"[INSIGHT]  {insight}")
    # ─────────────────────────────────────────────────────────────────────────

    # ── Step 7: Build & Return Final Response ──────────────────────────────────
    logger.info(f"[DONE]     Response ready for '{query}'.")

    return {
        "query": query,
        "prices": enriched_prices,
        "fair_price_range": {
            "min": fair_range.get("min"),
            "max": fair_range.get("max"),
        },
        "alternatives": alternatives,
        "uses": uses_text,
        "cheapest_option": cheapest,
        "insight": insight,
    }
    # ─────────────────────────────────────────────────────────────────────────


# ══════════════════════════════════════════════════════════════════════════════
# STARTUP / SHUTDOWN LIFECYCLE EVENTS
# ══════════════════════════════════════════════════════════════════════════════
@app.on_event("startup")
async def on_startup():
    """Runs once when the FastAPI server starts up."""
    logger.info("🚀  MedPrice AI backend started successfully.")
    logger.info("📄  Swagger docs available at → http://localhost:8000/docs")


@app.on_event("shutdown")
async def on_shutdown():
    """Runs once when the FastAPI server is shutting down."""
    logger.info("🛑  MedPrice AI backend shutting down. Goodbye!")
# ──────────────────────────────────────────────────────────────────────────────
