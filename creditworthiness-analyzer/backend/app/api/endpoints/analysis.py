# ================================================================
# FILE: backend/app/api/endpoints/analysis.py
# ================================================================
from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import ArticleAnalysisRequest, ArticleAnalysisResponse
from app.services.gpt_analyzer import GPTCreditworthinessAnalyzer
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

def get_gpt_analyzer():
    try:
        return GPTCreditworthinessAnalyzer()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"GPT analyzer not available: {e}")

@router.post("/article", response_model=ArticleAnalysisResponse)
async def analyze_article(
    request: ArticleAnalysisRequest,
    analyzer: GPTCreditworthinessAnalyzer = Depends(get_gpt_analyzer)
):
    """Analyze a single article for creditworthiness relevance"""
    try:
        analysis = await analyzer.analyze_article(
            title=request.title,
            content=request.content,
            url=request.url
        )
        
        return ArticleAnalysisResponse(
            relevance_level=analysis.relevance_level,
            risk_score=analysis.risk_score,
            entities=analysis.entities,
            risk_factors=analysis.risk_factors,
            risk_categories=analysis.risk_categories,
            timeline=analysis.timeline,
            summary=analysis.summary,
            confidence_score=analysis.confidence_score
        )
    
    except Exception as e:
        logger.error(f"Error analyzing article: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")


