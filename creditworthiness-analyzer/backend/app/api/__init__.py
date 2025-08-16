# ================================================================
# FILE: backend/app/api/__init__.py
# ================================================================
"""
API routes and endpoints
"""

from fastapi import APIRouter
from .endpoints import analysis, scraping, search

# Create main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(scraping.router, prefix="/scraping", tags=["scraping"])  
api_router.include_router(search.router, prefix="/search", tags=["search"])

__all__ = ["api_router"]
