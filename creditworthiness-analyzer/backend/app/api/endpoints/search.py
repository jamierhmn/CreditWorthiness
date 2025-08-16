# ================================================================
# FILE: backend/app/api/endpoints/search.py
# ================================================================
from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import CreditworthinessQuery
from app.services.weaviate_service import WeaviateService
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

async def get_weaviate_service():
    try:
        service = WeaviateService()
        await service.initialize()
        return service
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database not available: {e}")

@router.post("/creditworthiness")
async def search_creditworthiness_articles(
    query: CreditworthinessQuery,
    weaviate_service: WeaviateService = Depends(get_weaviate_service)
) -> List[Dict]:
    """Search creditworthiness articles with semantic search"""
    try:
        # Build filters
        filters = {}
        if query.min_relevance:
            filters["min_relevance"] = query.min_relevance.value
        if query.risk_score_range:
            filters["risk_score_range"] = query.risk_score_range
        if query.entities:
            filters["entities"] = query.entities
        if query.risk_categories:
            filters["risk_categories"] = query.risk_categories
        
        # Search articles
        articles = await weaviate_service.search_articles(
            query=query.query,
            limit=query.limit,
            filters=filters
        )
        
        return articles
    
    except Exception as e:
        logger.error(f"Error searching articles: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {e}")

@router.get("/analytics/dashboard")
async def get_dashboard_analytics(
    weaviate_service: WeaviateService = Depends(get_weaviate_service)
):
    """Get dashboard analytics data"""
    try:
        # This would typically aggregate data from Weaviate
        # For now, return mock data structure
        return {
            "total_articles": 0,
            "relevance_breakdown": {
                "HIGH": 0,
                "MEDIUM": 0,
                "LOW": 0
            },
            "risk_categories": {},
            "recent_articles": []
        }
    
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        raise HTTPException(status_code=500, detail=f"Dashboard data failed: {e}")

