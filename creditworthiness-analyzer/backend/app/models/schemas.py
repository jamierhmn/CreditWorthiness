from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime

class RelevanceLevel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    IRRELEVANT = "IRRELEVANT"

class ArticleAnalysisRequest(BaseModel):
    title: str = Field(..., description="Article title")
    content: str = Field(..., description="Article content")
    url: Optional[str] = Field("", description="Article URL")

class ArticleAnalysisResponse(BaseModel):
    relevance_level: RelevanceLevel
    risk_score: float = Field(..., ge=0, le=1)
    entities: List[str]
    risk_factors: List[str]
    risk_categories: List[str]
    timeline: Optional[str]
    summary: str
    confidence_score: float = Field(..., ge=0, le=1)

class CreditworthinessQuery(BaseModel):
    query: str = Field(..., description="Search query")
    limit: int = Field(10, ge=1, le=100, description="Number of results")
    min_relevance: Optional[RelevanceLevel] = RelevanceLevel.LOW
    risk_score_range: Optional[List[float]] = Field(None, description="[min, max] risk score")
    entities: Optional[List[str]] = Field(None, description="Filter by entities")
    risk_categories: Optional[List[str]] = Field(None, description="Filter by risk categories")

class ScrapingRequest(BaseModel):
    days_back: int = Field(7, ge=1, le=30)
    articles_per_query: int = Field(50, ge=10, le=100)
    min_relevance: RelevanceLevel = RelevanceLevel.LOW

class ScrapingStatus(BaseModel):
    task_id: str
    status: str
    message: str
    progress: Optional[Dict[str, Any]] = None
