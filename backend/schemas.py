"""
This file defines all API schemas for request and response validation.
It ensures consistency, readability, and auto-generated API documentation.

Project: MedPrice AI – Smart Medicine Price Intelligence Platform
"""

from pydantic import BaseModel, Field
from typing import List, Optional


# ---------------------------------------------------------------------------
# Medicine Price Model
# ---------------------------------------------------------------------------

class MedicinePrice(BaseModel):
    """Represents a medicine's price listing on a specific platform."""

    name: str = Field(..., description="Name of the medicine")
    platform: str = Field(..., description="Platform where price is listed (e.g., PharmEasy, 1mg)")
    price: float = Field(..., description="Price of the medicine in INR", ge=0)
    status: str = Field(
        ...,
        description="Price classification relative to fair range (e.g., 'Fair', 'Overpriced', 'Cheap')"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Paracetamol 500mg",
                "platform": "PharmEasy",
                "price": 25.50,
                "status": "Fair"
            }
        }


# ---------------------------------------------------------------------------
# Fair Price Range Model
# ---------------------------------------------------------------------------

class FairPriceRange(BaseModel):
    """Defines the acceptable fair price range for a medicine."""

    min: float = Field(..., description="Minimum fair price in INR", ge=0)
    max: float = Field(..., description="Maximum fair price in INR", ge=0)

    class Config:
        json_schema_extra = {
            "example": {
                "min": 20.0,
                "max": 35.0
            }
        }


# ---------------------------------------------------------------------------
# Search Response Model (Main Response)
# ---------------------------------------------------------------------------

class SearchResponse(BaseModel):
    """Main response model returned after a medicine price search."""

    query: str = Field(..., description="The medicine name or keyword that was searched")
    prices: List[MedicinePrice] = Field(
        ...,
        description="List of price listings across various platforms"
    )
    fair_price_range: FairPriceRange = Field(
        ...,
        description="AI-computed fair price range for the queried medicine"
    )
    alternatives: List[str] = Field(
        default=[],
        description="List of suggested alternative or generic medicines"
    )
    uses: Optional[str] = Field(
        default="General medical use.",
        description="Brief description of what the medicine is used for."
    )

    class Config:
        json_schema_extra = {
            "example": {
                "query": "Paracetamol 500mg",
                "prices": [
                    {"name": "Paracetamol 500mg", "platform": "PharmEasy", "price": 25.50, "status": "Fair"},
                    {"name": "Paracetamol 500mg", "platform": "1mg", "price": 40.00, "status": "Overpriced"}
                ],
                "fair_price_range": {"min": 20.0, "max": 35.0},
                "alternatives": ["Calpol 500mg", "Dolo 650mg"]
            }
        }


# ---------------------------------------------------------------------------
# Error Response Model
# ---------------------------------------------------------------------------

class ErrorResponse(BaseModel):
    """Standardised error response returned on API failures."""

    error: str = Field(..., description="Short error code or type (e.g., 'NOT_FOUND', 'INVALID_INPUT')")
    message: str = Field(..., description="Human-readable error message explaining what went wrong")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "NOT_FOUND",
                "message": "No pricing data found for the requested medicine."
            }
        }


# ---------------------------------------------------------------------------
# Barcode Response Model (Bonus Feature)
# ---------------------------------------------------------------------------

class BarcodeResponse(BaseModel):
    """Response model returned after scanning a medicine barcode."""

    name: Optional[str] = Field(None, description="Medicine name decoded from the barcode")
    manufacturer: Optional[str] = Field(None, description="Manufacturer name as listed on the package")
    verified: bool = Field(..., description="Whether the barcode maps to a verified medicine in the database")
    message: Optional[str] = Field(None, description="Additional context or warning regarding the scanned product")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Paracetamol 500mg",
                "manufacturer": "GSK Pharma",
                "verified": True,
                "message": "This medicine is verified and within the fair price range."
            }
        }
