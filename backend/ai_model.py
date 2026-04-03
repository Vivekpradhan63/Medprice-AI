"""
================================================================================
ai_model.py — MedPrice AI: Pricing Intelligence Engine
================================================================================
This module simulates an AI-powered pricing intelligence system.
In production, this can be replaced with a trained ML model using historical
pharma pricing data (e.g., XGBoost, LightGBM, or a neural pricing network).

Author      : MedPrice AI Team
Version     : 1.0.0
Environment : Hackathon Prototype
================================================================================
"""

# ---------------------------------------------------------------------------
# Standard Library Imports
# ---------------------------------------------------------------------------
import logging
from statistics import mean
from typing import Optional

# ---------------------------------------------------------------------------
# Project Configuration
# ---------------------------------------------------------------------------
# All tunable constants live in config.py — keeping this file model-focused.
from config import (
    FAIR_PRICE_LOWER_MULTIPLIER,
    FAIR_PRICE_UPPER_MULTIPLIER,
    ROUND_DECIMALS,
    ENABLE_LOGGING,          # bool  — toggles verbose output
    CONFIDENCE_THRESHOLD,    # int   — minimum data points for tight range
    CONFIDENCE_WIDE_BUFFER,  # float — extra buffer when data is sparse
)

# ---------------------------------------------------------------------------
# Logger Setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="[MedPrice AI] %(levelname)s » %(message)s"
)
logger = logging.getLogger(__name__)


# ============================================================================
# LAYER 1 — DATA EXTRACTION
# ============================================================================

def extract_prices(data: list) -> list[float]:
    """
    Extract all numeric prices from the raw platform data.

    This acts as the 'feature extraction' stage of the pipeline.
    In a production ML system, this layer would also handle normalisation,
    outlier removal, and currency conversion.

    Args:
        data (list): Raw medicine price records from multiple platforms.
                     Each record is a dict with at least a "price" key.

    Returns:
        list[float]: A flat list of cleaned price values.

    Example:
        >>> extract_prices([{"name": "paracetamol", "platform": "1mg", "price": 35}])
        [35.0]
    """
    prices = []

    for record in data:
        try:
            price = float(record.get("price", 0))
            if price > 0:                          # discard zero / negative prices
                prices.append(price)
        except (TypeError, ValueError):
            # Gracefully skip malformed records — production would log these.
            logger.warning("Skipped malformed record: %s", record)

    return prices


# ============================================================================
# LAYER 2 — STATISTICAL INFERENCE
# ============================================================================

def calculate_average(prices: list[float]) -> float:
    """
    Compute the mean price across all platforms.

    In a real ML model this would be a weighted or Bayesian average,
    factoring in platform reliability scores and recency of data.

    Args:
        prices (list[float]): Cleaned list of price values.

    Returns:
        float: Arithmetic mean, or 0.0 if the list is empty.
    """
    if not prices:
        return 0.0

    avg = mean(prices)

    if ENABLE_LOGGING:
        logger.info("Average price calculated: ₹%.2f (from %d data point(s))", avg, len(prices))

    return avg


# ============================================================================
# LAYER 3 — ADAPTIVE FAIR RANGE ENGINE
# ============================================================================

def _get_confidence_multipliers(num_data_points: int) -> tuple[float, float]:
    """
    Dynamically adjust price-range multipliers based on data confidence.

    Core Idea (Bonus Logic):
    ┌──────────────────────────────────────────────────────────┐
    │  Fewer data points  →  wider range  (more uncertainty)  │
    │  More data points   →  tighter range (higher confidence) │
    └──────────────────────────────────────────────────────────┘
    In production, this confidence score would come from the model's
    prediction interval or a calibrated uncertainty estimate.

    Args:
        num_data_points (int): Number of price observations available.

    Returns:
        tuple[float, float]: (lower_multiplier, upper_multiplier)
    """
    if num_data_points < CONFIDENCE_THRESHOLD:
        # Sparse data → widen the band to avoid misleading precision
        lower = FAIR_PRICE_LOWER_MULTIPLIER - CONFIDENCE_WIDE_BUFFER
        upper = FAIR_PRICE_UPPER_MULTIPLIER + CONFIDENCE_WIDE_BUFFER
    else:
        # Sufficient data → use standard multipliers from config
        lower = FAIR_PRICE_LOWER_MULTIPLIER
        upper = FAIR_PRICE_UPPER_MULTIPLIER

    return lower, upper


def calculate_fair_range(avg_price: float, num_data_points: int = 0) -> dict:
    """
    Apply AI-derived multipliers to compute the fair price band.

    Formula:
        min_price = avg_price × lower_multiplier
        max_price = avg_price × upper_multiplier

    The multipliers are adaptive — they widen when data is sparse and
    tighten when we have enough observations to be statistically confident.

    Args:
        avg_price       (float): Market average price.
        num_data_points (int)  : Number of observations (used for confidence).

    Returns:
        dict: {"min": float, "max": float}
    """
    lower_multiplier, upper_multiplier = _get_confidence_multipliers(num_data_points)

    min_price = round(avg_price * lower_multiplier, ROUND_DECIMALS)
    max_price = round(avg_price * upper_multiplier, ROUND_DECIMALS)

    return {"min": min_price, "max": max_price}


# ============================================================================
# LAYER 4 — EXPLAINABILITY MODULE  🔍
# ============================================================================

def explain_prediction(
    avg_price: float,
    fair_range: dict,
    num_data_points: Optional[int] = None
) -> str:
    """
    Generate a human-readable explanation of the AI's pricing decision.

    Explainability is a first-class citizen in responsible AI — regulators
    and end-users both benefit from understanding *why* a price band was set.
    In production, this would be powered by SHAP values or LIME explanations.

    Args:
        avg_price       (float): Market average used as the anchor.
        fair_range      (dict) : The computed {"min": ..., "max": ...} band.
        num_data_points (int)  : Optional — adds confidence context to output.

    Returns:
        str: Plain-language explanation suitable for UI display or audit logs.

    Example:
        "Based on market average ₹45.00, fair price is estimated between
         ₹36.00 – ₹50.00 (derived from 4 platform data point(s))."
    """
    base = (
        f"Based on market average ₹{avg_price:.2f}, "
        f"fair price is estimated between "
        f"₹{fair_range['min']} – ₹{fair_range['max']}"
    )

    if num_data_points is not None:
        confidence_label = (
            "high confidence" if num_data_points >= CONFIDENCE_THRESHOLD
            else "low confidence — wider range applied"
        )
        base += f" (derived from {num_data_points} platform data point(s); {confidence_label})"

    return base + "."


# ============================================================================
# MAIN INFERENCE FUNCTION  🚀
# ============================================================================

def predict_price(data: list) -> dict:
    """
    Master function — runs the full MedPrice AI inference pipeline.

    Pipeline Stages:
    ┌─────────────────────────────────────────────────────────────┐
    │  Stage 1 │ Data Extraction      → extract_prices()          │
    │  Stage 2 │ Statistical Inference → calculate_average()      │
    │  Stage 3 │ Adaptive Range Engine → calculate_fair_range()   │
    │  Stage 4 │ Explainability        → explain_prediction()     │
    └─────────────────────────────────────────────────────────────┘

    This architecture mirrors a real ML inference pipeline where each
    stage can be independently swapped, tested, or retrained.

    Args:
        data (list): List of medicine price dicts from multiple platforms.
                     Expected structure:
                     [
                       {"name": "paracetamol", "platform": "1mg",      "price": 35},
                       {"name": "paracetamol", "platform": "pharmeasy", "price": 50},
                     ]

    Returns:
        dict: {
            "min":         float,  — lower bound of fair price range
            "max":         float,  — upper bound of fair price range
            "avg":         float,  — market average used as anchor
            "data_points": int,    — number of observations
            "explanation": str,    — human-readable AI rationale
        }
    """
    if ENABLE_LOGGING:
        logger.info("Predicting fair price... (records received: %d)", len(data))

    # ── Edge Case: empty input ───────────────────────────────────────────────
    if not data:
        logger.warning("No data provided. Returning zero range.")
        return {
            "min": 0,
            "max": 0,
            "avg": 0,
            "data_points": 0,
            "explanation": "Insufficient data to generate a price prediction.",
        }

    # ── Stage 1: Feature Extraction ──────────────────────────────────────────
    prices = extract_prices(data)

    if not prices:
        logger.warning("No valid prices found after extraction.")
        return {
            "min": 0,
            "max": 0,
            "avg": 0,
            "data_points": 0,
            "explanation": "No valid price data found after preprocessing.",
        }

    # ── Stage 2: Statistical Inference ───────────────────────────────────────
    avg_price = calculate_average(prices)

    # ── Stage 3: Adaptive Fair Range Engine ──────────────────────────────────
    fair_range = calculate_fair_range(avg_price, num_data_points=len(prices))

    # ── Stage 4: Explainability ───────────────────────────────────────────────
    explanation = explain_prediction(avg_price, fair_range, num_data_points=len(prices))

    if ENABLE_LOGGING:
        logger.info("Prediction complete. %s", explanation)

    # ── Structured Response ───────────────────────────────────────────────────
    return {
        "min":         fair_range["min"],
        "max":         fair_range["max"],
        "avg":         round(avg_price, ROUND_DECIMALS),
        "data_points": len(prices),
        "explanation": explanation,
    }


# ============================================================================
# QUICK SMOKE-TEST  (run: python ai_model.py)
# ============================================================================

if __name__ == "__main__":
    sample_data = [
        {"name": "paracetamol", "platform": "1mg",       "price": 35},
        {"name": "paracetamol", "platform": "pharmeasy", "price": 50},
        {"name": "paracetamol", "platform": "netmeds",   "price": 42},
        {"name": "paracetamol", "platform": "apollo",    "price": 38},
    ]

    result = predict_price(sample_data)

    print("\n" + "=" * 60)
    print("  MedPrice AI — Prediction Result")
    print("=" * 60)
    print(f"  Fair Price Range : ₹{result['min']}  –  ₹{result['max']}")
    print(f"  Market Average   : ₹{result['avg']}")
    print(f"  Data Points Used : {result['data_points']}")
    print(f"  AI Explanation   : {result['explanation']}")
    print("=" * 60 + "\n")