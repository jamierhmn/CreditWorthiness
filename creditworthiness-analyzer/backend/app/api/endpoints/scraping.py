# ================================================================
# FILE: backend/app/api/endpoints/scraping.py
# ================================================================
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import ScrapingRequest, ScrapingStatus
from app.services.news_scraper import NewsAPIScraper
from app.services.weaviate_service import WeaviateService
import logging
import uuid
import asyncio

logger = logging.getLogger(__name__)
router = APIRouter()

# Store for tracking background tasks
scraping_tasks = {}

@router.post("/start", response_model=ScrapingStatus)
async def start_comprehensive_scraping(
    request: ScrapingRequest,
    background_tasks: BackgroundTasks
):
    """Start comprehensive news scraping"""
    task_id = str(uuid.uuid4())
    
    # Initialize task status
    scraping_tasks[task_id] = {
        "status": "started",
        "message": "Scraping task initiated",
        "progress": {"articles_scraped": 0, "articles_analyzed": 0, "articles_stored": 0}
    }
    
    # Start background task
    background_tasks.add_task(
        run_scraping_task,
        task_id,
        request.days_back,
        request.articles_per_query,
        request.min_relevance
    )
    
    return ScrapingStatus(
        task_id=task_id,
        status="started",
        message="Scraping task initiated",
        progress=scraping_tasks[task_id]["progress"]
    )

@router.get("/status/{task_id}", response_model=ScrapingStatus)
async def get_scraping_status(task_id: str):
    """Get status of scraping task"""
    if task_id not in scraping_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task_info = scraping_tasks[task_id]
    return ScrapingStatus(
        task_id=task_id,
        status=task_info["status"],
        message=task_info["message"],
        progress=task_info.get("progress")
    )

async def run_scraping_task(task_id: str, days_back: int, articles_per_query: int, min_relevance: str):
    """Background task for comprehensive scraping"""
    try:
        # Update status
        scraping_tasks[task_id]["status"] = "scraping"
        scraping_tasks[task_id]["message"] = "Scraping news articles..."
        
        # Initialize services
        scraper = NewsAPIScraper()
        weaviate_service = WeaviateService()
        await weaviate_service.initialize()
        
        # Step 1: Scrape articles
        raw_articles = await scraper.scrape_comprehensive_news(days_back, articles_per_query)
        scraping_tasks[task_id]["progress"]["articles_scraped"] = len(raw_articles)
        
        # Step 2: Analyze with GPT
        scraping_tasks[task_id]["status"] = "analyzing"
        scraping_tasks[task_id]["message"] = "Analyzing articles with GPT..."
        
        from app.models.schemas import RelevanceLevel
        min_rel_enum = RelevanceLevel(min_relevance)
        relevant_articles = await scraper.analyze_and_filter_articles(raw_articles, min_rel_enum)
        scraping_tasks[task_id]["progress"]["articles_analyzed"] = len(relevant_articles)
        
        # Step 3: Store in Weaviate
        scraping_tasks[task_id]["status"] = "storing"
        scraping_tasks[task_id]["message"] = "Storing articles in database..."
        
        success = await weaviate_service.store_articles(relevant_articles)
        if success:
            scraping_tasks[task_id]["progress"]["articles_stored"] = len(relevant_articles)
            scraping_tasks[task_id]["status"] = "completed"
            scraping_tasks[task_id]["message"] = f"Successfully processed {len(relevant_articles)} relevant articles"
        else:
            scraping_tasks[task_id]["status"] = "failed"
            scraping_tasks[task_id]["message"] = "Failed to store articles"
        
    except Exception as e:
        logger.error(f"Scraping task {task_id} failed: {e}")
        scraping_tasks[task_id]["status"] = "failed"
        scraping_tasks[task_id]["message"] = f"Task failed: {str(e)}"

