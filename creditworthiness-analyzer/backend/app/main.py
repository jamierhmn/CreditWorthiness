from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.logging import setup_logging
from app.api.endpoints import analysis, scraping, search
from app.services.weaviate_service import WeaviateService

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up GPT-Enhanced Creditworthiness Analysis API")
    
    # Initialize Weaviate
    try:
        weaviate_service = WeaviateService()
        await weaviate_service.initialize()
        app.state.weaviate_service = weaviate_service
        logger.info("Weaviate service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Weaviate: {e}")
        app.state.weaviate_service = None
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")

app = FastAPI(
    title="GPT-Enhanced Creditworthiness Analysis API",
    description="Advanced creditworthiness analysis system with GPT-4 integration",
    version="2.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analysis.router, prefix="/api/v1/analysis", tags=["analysis"])
app.include_router(scraping.router, prefix="/api/v1/scraping", tags=["scraping"])
app.include_router(search.router, prefix="/api/v1/search", tags=["search"])

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "GPT-Enhanced Creditworthiness Analysis API",
        "version": "2.0.0",
        "status": "healthy"
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "services": {
            "weaviate": app.state.weaviate_service is not None,
            "gpt_analyzer": settings.OPENAI_API_KEY is not None,
            "news_scraper": settings.NEWSAPI_KEY is not None
        }
    }
